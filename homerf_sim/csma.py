"""Конкурентный доступ CSMA/CA в асинхронном периоде суперкадра SWAP.

Асинхронный период разбит на минислоты. Узел данных с ожидающим
кадром пытается передать в случайно выбранном минислоте в пределах
текущего окна конкуренции (contention window, CW); если минислот
выбрали несколько узлов одновременно — фиксируется коллизия, и
каждый из участников удваивает CW (экспоненциальный backoff) и
повторяет попытку в следующем асинхронном периоде, пока CW не
достигнет верхней границы `CW_MAX`.

Детерминированность для тестов обеспечивается тем, что выбор
минислота производится генератором `random.Random`, инициализируемым
явно переданным seed — это не эмуляция настоящего радиоэфира, а
учебная модель конкуренции за общую среду.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field

from .node import Node, NodeState

CW_MIN = 2
CW_MAX = 32


@dataclass
class ContentionResult:
    successful: list[str]          # id узлов, успешно передавших кадр
    collided: list[str]            # id узлов, попавших в коллизию
    slot_of: dict[str, int]        # выбранный минислот каждого участника


@dataclass
class CsmaController:
    """Контроллер конкурентного доступа для одной сети SWAP."""

    minislots: int
    rng: random.Random = field(default_factory=random.Random)
    _cw: dict[str, int] = field(default_factory=dict)

    def cw_of(self, node_id: str) -> int:
        return self._cw.get(node_id, CW_MIN)

    def reset(self, node_id: str) -> None:
        self._cw[node_id] = CW_MIN

    def run_contention_period(self, contenders: list[Node]) -> ContentionResult:
        """Разыгрывает один асинхронный период для списка узлов данных,
        у которых есть кадры на передачу (`pending_frames > 0`)."""
        active = [n for n in contenders if n.is_data() and n.pending_frames > 0]
        slot_of: dict[str, int] = {}
        for node in active:
            cw = min(self.cw_of(node.node_id), self.minislots)
            slot_of[node.node_id] = self.rng.randrange(cw)

        by_slot: dict[int, list[str]] = {}
        for node_id, slot in slot_of.items():
            by_slot.setdefault(slot, []).append(node_id)

        successful: list[str] = []
        collided: list[str] = []
        for slot, node_ids in by_slot.items():
            if len(node_ids) == 1:
                successful.append(node_ids[0])
            else:
                collided.extend(node_ids)

        for node_id in successful:
            self.reset(node_id)
        for node_id in collided:
            self._cw[node_id] = min(self.cw_of(node_id) * 2, CW_MAX)

        return ContentionResult(successful=successful, collided=collided, slot_of=slot_of)
