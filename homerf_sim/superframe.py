"""Структура суперкадра SWAP.

Суперкадр открывается маяком (beacon), который точка подключения
передаёт для синхронизации узлов, затем следует изохронный период
из фиксированного числа TDMA-слотов (до шести одновременных
полнодуплексных голосовых соединений — ограничение спецификации
SWAP), и завершается асинхронный период CSMA/CA, разбитый на
минислоты для передачи пакетных данных.
"""

from __future__ import annotations

from dataclasses import dataclass

MAX_VOICE_SLOTS = 6  # до 6 полнодуплексных голосовых соединений (спецификация SWAP)


@dataclass(frozen=True)
class SuperFrame:
    """Параметры суперкадра: длины его фаз в тактах симуляции."""

    beacon_ticks: int = 1
    voice_slots: int = 4          # фактически используемое число TDMA-слотов (<= MAX_VOICE_SLOTS)
    ticks_per_voice_slot: int = 1
    csma_minislots: int = 8
    ticks_per_minislot: int = 1

    def __post_init__(self) -> None:
        if not (0 < self.voice_slots <= MAX_VOICE_SLOTS):
            raise ValueError(f"voice_slots должен быть в диапазоне 1..{MAX_VOICE_SLOTS}")

    @property
    def tdma_length(self) -> int:
        return self.voice_slots * self.ticks_per_voice_slot

    @property
    def csma_length(self) -> int:
        return self.csma_minislots * self.ticks_per_minislot

    @property
    def total_length(self) -> int:
        return self.beacon_ticks + self.tdma_length + self.csma_length

    def phase_at(self, offset: int) -> str:
        """Возвращает фазу суперкадра ('beacon' | 'tdma' | 'csma') для
        такта `offset`, отсчитанного от начала текущего суперкадра."""
        if offset < 0 or offset >= self.total_length:
            raise ValueError("offset вне длины суперкадра")
        if offset < self.beacon_ticks:
            return "beacon"
        if offset < self.beacon_ticks + self.tdma_length:
            return "tdma"
        return "csma"

    def voice_slot_index(self, offset: int) -> int:
        """Номер TDMA-слота (с нуля) для такта `offset` в фазе tdma."""
        if self.phase_at(offset) != "tdma":
            raise ValueError("offset не принадлежит фазе tdma")
        return (offset - self.beacon_ticks) // self.ticks_per_voice_slot
