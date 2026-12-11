"""Единый протокол действий Connection Point и узлов сети.

Каждое сообщение снабжается меткой такта суперкадра и префиксом,
указывающим источник действия: [CP] — точка подключения (контроллер
сети, аналог ядра), [узел <id>] — действие конкретного устройства.
Это позволяет студенту видеть, какие решения принимает контроллер
сети, а какие — отдельное устройство.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class ProtocolLog:
    """Накопитель протокола: хранит записи и умеет печатать их в консоль."""

    records: list[str] = field(default_factory=list)
    quiet: bool = False

    def emit(self, tick: int, source: str, message: str) -> None:
        line = f"[t={tick:04d}] [{source}] {message}"
        self.records.append(line)
        if not self.quiet:
            print(line)

    def cp(self, tick: int, message: str) -> None:
        self.emit(tick, "CP", message)

    def node(self, tick: int, node_id: str, message: str) -> None:
        self.emit(tick, f"узел {node_id}", message)

    def dump(self) -> str:
        return "\n".join(self.records)
