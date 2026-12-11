"""Узлы сети SWAP и их конечный автомат состояний.

Состояния узла соответствуют диаграмме состояний протокола SWAP,
приведённой в статье (раздел 2): IDLE -> SCANNING -> SYNCHRONIZED,
далее узел либо занимает изохронный TDMA-слот (голосовой узел),
либо конкурирует за асинхронный период по CSMA/CA (узел данных),
а в периоды бездействия переходит в SLEEP для экономии питания.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum, auto


class NodeState(Enum):
    IDLE = auto()
    SCANNING = auto()
    SYNCHRONIZED = auto()
    ISOCHRONOUS = auto()   # узел в своём TDMA-слоте (только VoiceNode)
    CONTENDING = auto()    # узел участвует в конкуренции CSMA/CA (только DataNode)
    SLEEP = auto()


class NodeKind(Enum):
    VOICE = auto()
    DATA = auto()


@dataclass
class Node:
    """Базовый класс узла сети SWAP."""

    node_id: str
    kind: NodeKind
    state: NodeState = NodeState.IDLE
    assigned_slot: int | None = None  # только для голосовых узлов
    pending_frames: int = 0           # только для узлов данных
    history: list[tuple[int, NodeState]] = field(default_factory=list)

    def transition(self, tick: int, new_state: NodeState) -> None:
        self.state = new_state
        self.history.append((tick, new_state))

    def is_voice(self) -> bool:
        return self.kind is NodeKind.VOICE

    def is_data(self) -> bool:
        return self.kind is NodeKind.DATA


def make_voice_node(node_id: str) -> Node:
    return Node(node_id=node_id, kind=NodeKind.VOICE)


def make_data_node(node_id: str, pending_frames: int = 0) -> Node:
    return Node(node_id=node_id, kind=NodeKind.DATA, pending_frames=pending_frames)
