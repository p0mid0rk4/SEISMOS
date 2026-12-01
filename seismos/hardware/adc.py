"""Драйверы АЦП для узлов SEISMOS.

Поддерживаются:
* ``ADS131M08`` — 8-канальный 24-битный АЦП с одновременной выборкой
  каналов (фактическая комплектация узла сбора); подключается по SPI;
* ``ADS1256`` — 24-битный АЦП (8 каналов) с последовательным опросом
  каналов через мультиплексор; альтернативный вариант узла;
* ``SimulatedADC`` — программный источник отсчётов для стендов, тестов
  и демонстрации системы без физического оборудования.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Protocol

import numpy as np

try:  # pragma: no cover - зависит от платформы
    import spidev  # type: ignore
except Exception:  # noqa: BLE001
    spidev = None  # type: ignore


@dataclass
class ADCReading:
    """Один отсчёт АЦП."""

    channel: int
    raw: int
    volts: float
    ts: float = field(default_factory=time.time)


class ADC(Protocol):
    """Интерфейс АЦП."""

    def read(self, channel: int, count: int) -> np.ndarray: ...
    def close(self) -> None: ...


class ADS1256:
    """Драйвер 24-битного АЦП ADS1256 (SPI).

    Реализована работа через ``spidev`` с регистровым доступом. Класс
    пригоден для встраиваемых узлов на базе одноплатных компьютеров.
    """

    # Команды ADS1256
    CMD_WAKEUP = 0x00
    CMD_RDATA = 0x01
    CMD_SDATAC = 0x0F
    CMD_RREG = 0x10
    CMD_WREG = 0x50
    CMD_SYNC = 0xFC

    def __init__(
        self,
        bus: int = 0,
        device: int = 0,
        vref: float = 2.5,
        gain: float = 1.0,
        sample_rate: int = 1000,
        spi: object | None = None,
    ) -> None:
        self.vref = vref
        self.gain = gain
        self.sample_rate = sample_rate
        self._spi = spi
        if self._spi is None and spidev is not None:  # pragma: no cover - железо
            self._spi = spidev.SpiDev()
            self._spi.open(bus, device)
            self._spi.max_speed_hz = 1_920_000
            self._spi.mode = 0b01

    @property
    def lsb_volts(self) -> float:
        """Вес младшего разряда, В."""
        return (2.0 * self.vref / self.gain) / float(2**23 - 1)

    def _read_raw(self, channel: int) -> int:  # pragma: no cover - железо
        if self._spi is None:
            raise RuntimeError("SPI-устройство не инициализировано")
        # Установка мультиплексора и синхронизация
        mux = (channel & 0x0F) << 4
        self._spi.xfer2([self.CMD_WREG | 0x01, 0x00, mux])
        self._spi.xfer2([self.CMD_SYNC])
        self._spi.xfer2([self.CMD_WAKEUP])
        time.sleep(1.0 / self.sample_rate)
        resp = self._spi.xfer2([self.CMD_RDATA, 0x00, 0x00, 0x00])
        raw = (resp[1] << 16) | (resp[2] << 8) | resp[3]
        if raw & 0x800000:
            raw -= 0x1000000
        return raw

    def read(self, channel: int, count: int) -> np.ndarray:
        out = np.empty(count, dtype=np.float64)
        for i in range(count):
            raw = self._read_raw(channel)
            out[i] = raw * self.lsb_volts
        return out

    def close(self) -> None:  # pragma: no cover - железо
        if self._spi is not None:
            self._spi.close()


class ADS131M08:
    """Драйвер 8-канального 24-битного АЦП ADS131M08 (SPI).

    В отличие от ``ADS1256`` все восемь каналов оцифровываются
    одновременно, поэтому каждый кадр содержит отсчёт каждого канала.
    Кадр начинается со слова ``STATUS``, далее идут слова каналов 0…7
    (и слово CRC, если он включён). Слова знаковые, старшим битом вперёд.

    Параметры ``word_bytes`` (2/3/4) и ``crc`` соответствуют настройке
    регистра ``MODE``. По умолчанию используется 24-битное слово без CRC —
    типовой режим готовых модулей на ADS131M08.
    """

    # Команды ADS131M08 (таблица команд даташита)
    CMD_NULL = 0x0000
    CMD_RESET = 0x0011
    CMD_STANDBY = 0x0022
    CMD_WAKEUP = 0x0033
    CMD_LOCK = 0x0555
    CMD_UNLOCK = 0x0655
    CMD_RREG = 0xA000
    CMD_WREG = 0x6000

    NUM_CHANNELS = 8

    def __init__(
        self,
        bus: int = 0,
        device: int = 0,
        vref: float = 1.2,
        gain: float = 1.0,
        word_bytes: int = 3,
        crc: bool = False,
        spi: object | None = None,
    ) -> None:
        if word_bytes not in (2, 3, 4):
            raise ValueError("word_bytes должен быть 2, 3 или 4")
        self.vref = vref
        self.gain = gain
        self.word_bytes = word_bytes
        self.crc = crc
        self._spi = spi
        if self._spi is None and spidev is not None:  # pragma: no cover - железо
            self._spi = spidev.SpiDev()
            self._spi.open(bus, device)
            self._spi.max_speed_hz = 4_000_000
            self._spi.mode = 0b01

    @property
    def lsb_volts(self) -> float:
        """Вес младшего разряда, В. Диапазон входов ±VREF/GAIN."""
        return self.vref / (self.gain * float(2**23))

    @property
    def frame_bytes(self) -> int:
        """Длина кадра данных, байт."""
        words = 1 + self.NUM_CHANNELS  # STATUS + каналы
        if self.crc:
            words += 1
        return words * self.word_bytes

    def _encode(self, value: int) -> list[int]:
        mask = (1 << (8 * self.word_bytes)) - 1
        return list((value & mask).to_bytes(self.word_bytes, "big"))

    def _decode(self, word: bytes) -> int:
        return int.from_bytes(word, "big", signed=True)

    def _transfer(self, payload: list[int]) -> bytes:  # pragma: no cover - железо
        if self._spi is None:
            raise RuntimeError("SPI-устройство не инициализировано")
        return bytes(self._spi.xfer2(payload))

    def read_frames(self, count: int) -> np.ndarray:
        """Считать ``count`` кадров: массив (count, 8) в вольтах."""
        out = np.empty((count, self.NUM_CHANNELS), dtype=np.float64)
        frame_len = self.frame_bytes
        for i in range(count):
            rx = self._transfer([0x00] * frame_len)
            for ch in range(self.NUM_CHANNELS):
                offset = (1 + ch) * self.word_bytes
                code = self._decode(rx[offset:offset + self.word_bytes])
                out[i, ch] = code * self.lsb_volts
        return out

    def read(self, channel: int, count: int) -> np.ndarray:
        if not 0 <= channel < self.NUM_CHANNELS:
            raise ValueError("Канал вне диапазона 0..7")
        return self.read_frames(count)[:, channel]

    def command(self, command: int) -> bytes:
        """Передать команду (NULL, RESET, WAKEUP, …) и вернуть ответ."""
        return self._transfer(self._encode(command))

    def read_register(self, address: int) -> int:
        """Прочитать 16-битный регистр (RREG, затем NULL)."""
        self.command(self.CMD_RREG | ((address & 0x7F) << 7))
        resp = self.command(self.CMD_NULL)
        word = resp[: self.word_bytes]
        return int.from_bytes(word, "big") & 0xFFFF

    def write_register(self, address: int, value: int) -> None:
        """Записать 16-битный регистр (WREG)."""
        opcode = self.CMD_WREG | ((address & 0x7F) << 7)
        self._transfer(self._encode(opcode) + self._encode(value & 0xFFFF))

    def close(self) -> None:  # pragma: no cover - железо
        if self._spi is not None:
            self._spi.close()


class SimulatedADC:
    """Программный АЦП для стендов и автотестов.

    Генерирует шум и, при необходимости, внешний сигнал, добавляемый
    через ``inject``. Позволяет воспроизводить поведение реального
    тракта без аппаратного обеспечения.
    """

    def __init__(
        self,
        sample_rate: int = 1000,
        noise_mv: float = 0.6,
        seed: int | None = None,
        vref: float = 2.5,
    ) -> None:
        self.sample_rate = sample_rate
        self.noise_mv = noise_mv
        self.vref = vref
        self._rng = np.random.default_rng(seed)
        self._pending: dict[int, np.ndarray] = {}

    def inject(self, channel: int, signal: np.ndarray) -> None:
        """Добавить внешний сигнал (В) к следующему чтению канала."""
        self._pending.setdefault(channel, np.zeros(0))
        self._pending[channel] = np.concatenate([self._pending[channel], signal])

    def read(self, channel: int, count: int) -> np.ndarray:
        noise = self._rng.normal(0.0, self.noise_mv / 1000.0, size=count)
        pending = self._pending.get(channel)
        if pending is not None and pending.size > 0:
            take = min(count, pending.size)
            noise[:take] += pending[:take]
            self._pending[channel] = pending[take:]
        return noise

    def close(self) -> None:
        self._pending.clear()


class ADCChain:
    """Последовательное подключение датчиков к одному АЦП.

    Датчики цепочки переключаются мультиплексором АЦП по каналам
    последовательно один за другим, что позволяет на одном узле
    обслуживать группу геофонов.
    """

    def __init__(self, adc: ADC, channels: list[int], sample_rate: int = 1000) -> None:
        self.adc = adc
        self.channels = channels
        self.sample_rate = sample_rate
        self._cursor = 0

    def next_channel(self) -> int:
        ch = self.channels[self._cursor % len(self.channels)]
        self._cursor += 1
        return ch

    def read_round(self, samples_per_channel: int = 1) -> dict[int, np.ndarray]:
        """Считать по одному блоку со всех каналов цепочки."""
        out: dict[int, np.ndarray] = {}
        for ch in self.channels:
            out[ch] = self.adc.read(ch, samples_per_channel)
        return out

    def close(self) -> None:
        self.adc.close()
