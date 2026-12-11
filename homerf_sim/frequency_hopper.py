"""Частотный хоппинг (FHSS) в протоколе SWAP.

Согласно технической спецификации SWAP (HomeRF Working Group, 1998),
сеть работает в диапазоне 2400 МГц ISM со скачкообразной перестройкой
частоты со скоростью около 50 скачков в секунду; последовательность
скачков определяется 48-разрядным идентификатором сети (NWID), что
позволяет нескольким сетям работать в одном помещении независимо,
не мешая друг другу. Модель воспроизводит эту идею: псевдослучайная,
но детерминированная (при фиксированном NWID) последовательность
номеров канала, одинаковая у Connection Point и у синхронизированных
с ним узлов.
"""

from __future__ import annotations

TOTAL_CHANNELS = 75  # условное число каналов в пределах ISM-диапазона 2,4 ГГц
HOPS_PER_SUPERFRAME = 1  # для наглядности: один скачок на один суперкадр


class FrequencyHopper:
    """Генератор детерминированной последовательности скачков частоты.

    Последовательность строится как перестановка `TOTAL_CHANNELS`
    каналов, зависящая только от `network_id`. Любой узел, знающий
    NWID сети, может независимо вычислить номер канала для заданного
    индекса скачка — так в SWAP синхронизируются устройства без
    передачи самой таблицы хоппинга по эфиру.
    """

    def __init__(self, network_id: int, total_channels: int = TOTAL_CHANNELS) -> None:
        if total_channels < 2:
            raise ValueError("total_channels должен быть не меньше 2")
        self.network_id = network_id
        self.total_channels = total_channels
        self._sequence = self._build_sequence()

    def _build_sequence(self) -> list[int]:
        # Линейный конгруэнтный генератор на основе NWID — даёт
        # воспроизводимую перестановку без использования модуля random,
        # что упрощает тестирование (одинаковый NWID -> одинаковая
        # последовательность на разных прогонах и разных машинах).
        channels = list(range(self.total_channels))
        state = (self.network_id * 2654435761) & 0xFFFFFFFF
        sequence: list[int] = []
        while channels:
            state = (state * 1103515245 + 12345) & 0xFFFFFFFF
            idx = state % len(channels)
            sequence.append(channels.pop(idx))
        return sequence

    def channel_at(self, hop_index: int) -> int:
        """Номер канала для заданного индекса скачка (0, 1, 2, ...)."""
        return self._sequence[hop_index % len(self._sequence)]

    def channel_for_tick(self, tick: int, superframe_length: int) -> int:
        """Номер канала для такта `tick` при длине суперкадра
        `superframe_length` (один скачок на `HOPS_PER_SUPERFRAME`
        суперкадров)."""
        superframe_index = tick // superframe_length
        hop_index = superframe_index // HOPS_PER_SUPERFRAME
        return self.channel_at(hop_index)
