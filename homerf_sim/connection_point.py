"""Connection Point — контроллер сети SWAP (аналог точки доступа/ядра).

Connection Point отвечает за:
  * регистрацию узлов в сети (присвоение TDMA-слота голосовым узлам,
    либо допуск узла данных к конкуренции CSMA/CA);
  * выполнение суперкадра: передачу маяка, обслуживание изохронного
    периода, запуск периода конкуренции CSMA/CA;
  * ведение таблицы занятых слотов и освобождение слотов при выходе
    узла из сети;
  * протоколирование всех перечисленных действий.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .csma import CsmaController
from .frequency_hopper import FrequencyHopper
from .logging_utils import ProtocolLog
from .node import Node, NodeKind, NodeState
from .superframe import SuperFrame


class CapacityError(RuntimeError):
    """Нет свободных TDMA-слотов для нового голосового соединения."""


@dataclass
class ConnectionPoint:
    network_id: int
    frame: SuperFrame = field(default_factory=SuperFrame)
    log: ProtocolLog = field(default_factory=ProtocolLog)

    def __post_init__(self) -> None:
        self.hopper = FrequencyHopper(self.network_id)
        self.csma = CsmaController(minislots=self.frame.csma_minislots)
        self.nodes: dict[str, Node] = {}
        self._slot_table: dict[int, str] = {}  # номер слота -> node_id
        self._tick = 0

    # -- регистрация и выход из сети -----------------------------------

    def register(self, node: Node) -> None:
        if node.kind is NodeKind.VOICE:
            free_slot = next(
                (s for s in range(self.frame.voice_slots) if s not in self._slot_table),
                None,
            )
            if free_slot is None:
                raise CapacityError(
                    f"нет свободных TDMA-слотов (занято {len(self._slot_table)} из {self.frame.voice_slots})"
                )
            self._slot_table[free_slot] = node.node_id
            node.assigned_slot = free_slot
            node.transition(self._tick, NodeState.SYNCHRONIZED)
            self.log.cp(self._tick, f"узел {node.node_id} зарегистрирован, выделен TDMA-слот #{free_slot}")
        else:
            node.transition(self._tick, NodeState.SYNCHRONIZED)
            self.csma.reset(node.node_id)
            self.log.cp(self._tick, f"узел {node.node_id} зарегистрирован как узел данных (асинхронный период)")
        self.nodes[node.node_id] = node

    def unregister(self, node_id: str) -> None:
        node = self.nodes.pop(node_id)
        if node.assigned_slot is not None:
            del self._slot_table[node.assigned_slot]
            self.log.cp(self._tick, f"узел {node_id} покинул сеть, TDMA-слот #{node.assigned_slot} освобождён")
        else:
            self.log.cp(self._tick, f"узел {node_id} покинул сеть")
        node.transition(self._tick, NodeState.IDLE)

    # -- выполнение суперкадра -------------------------------------------

    def run_superframe(self) -> None:
        """Выполняет один полный суперкадр: маяк, TDMA-период, CSMA/CA-период."""
        sf_start = self._tick
        channel = self.hopper.channel_for_tick(sf_start, self.frame.total_length)
        self.log.cp(sf_start, f"маяк суперкадра, канал #{channel} (NWID={self.network_id})")
        self._tick += self.frame.beacon_ticks

        self._run_tdma_period()
        self._run_csma_period()

        assert self._tick == sf_start + self.frame.total_length

    def _run_tdma_period(self) -> None:
        for slot in range(self.frame.voice_slots):
            node_id = self._slot_table.get(slot)
            if node_id is None:
                self._tick += self.frame.ticks_per_voice_slot
                continue
            node = self.nodes[node_id]
            node.transition(self._tick, NodeState.ISOCHRONOUS)
            self.log.node(self._tick, node_id, f"передача в изохронном TDMA-слоте #{slot}")
            node.transition(self._tick, NodeState.SYNCHRONIZED)
            self._tick += self.frame.ticks_per_voice_slot

    def _run_csma_period(self) -> None:
        contenders = [n for n in self.nodes.values() if n.is_data()]
        if any(n.pending_frames > 0 for n in contenders):
            result = self.csma.run_contention_period(contenders)
            for node_id in result.successful:
                node = self.nodes[node_id]
                node.transition(self._tick, NodeState.CONTENDING)
                node.pending_frames -= 1
                self.log.node(
                    self._tick,
                    node_id,
                    f"успешная передача в минислоте #{result.slot_of[node_id]} (CW сброшено)",
                )
                node.transition(self._tick, NodeState.SYNCHRONIZED)
            for node_id in result.collided:
                node = self.nodes[node_id]
                self.log.node(
                    self._tick,
                    node_id,
                    f"коллизия в минислоте #{result.slot_of[node_id]}, backoff -> CW={self.csma.cw_of(node_id)}",
                )
        else:
            self.log.cp(self._tick, "асинхронный период: нет узлов данных с ожидающими кадрами")
        self._tick += self.frame.csma_length

    @property
    def tick(self) -> int:
        return self._tick
