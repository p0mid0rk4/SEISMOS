"""Тесты драйвера АЦП ADS131M08 (без физического оборудования)."""

from __future__ import annotations

import numpy as np
import pytest

from seismos.hardware.adc import ADS131M08


class FakeSPI:
    """Подмена ``spidev``: отдаёт заготовленные кадры по порядку."""

    def __init__(self, responses: list[list[int]]) -> None:
        self._responses = list(responses)
        self.sent: list[list[int]] = []

    def xfer2(self, payload: list[int]) -> list[int]:
        self.sent.append(list(payload))
        if self._responses:
            return self._responses.pop(0)
        return [0x00] * len(payload)


def _word(code: int, word_bytes: int = 3) -> list[int]:
    mask = (1 << (8 * word_bytes)) - 1
    return list((code & mask).to_bytes(word_bytes, "big"))


def _frame(codes: list[int], word_bytes: int = 3, status: int = 0) -> list[int]:
    data = _word(status, word_bytes)
    for code in codes:
        data += _word(code, word_bytes)
    return data


def test_lsb_volts_matches_input_range():
    adc = ADS131M08(vref=1.2, gain=1.0)
    assert adc.lsb_volts == pytest.approx(1.2 / 2**23)


def test_frame_bytes_default_and_with_crc():
    assert ADS131M08().frame_bytes == 9 * 3
    assert ADS131M08(crc=True).frame_bytes == 10 * 3
    assert ADS131M08(word_bytes=2).frame_bytes == 9 * 2


def test_read_frames_decodes_signed_channels():
    codes = [1000, -1000, 0, 1, -1, 8388607, -8388608, 0]
    spi = FakeSPI([_frame(codes)])
    adc = ADS131M08(spi=spi)

    frames = adc.read_frames(1)

    assert frames.shape == (1, 8)
    assert frames[0, 0] == pytest.approx(1000 * adc.lsb_volts)
    assert frames[0, 1] == pytest.approx(-1000 * adc.lsb_volts)
    assert frames[0, 5] == pytest.approx(8388607 * adc.lsb_volts)
    assert frames[0, 6] == pytest.approx(-8388608 * adc.lsb_volts)
    assert spi.sent[0] == [0x00] * adc.frame_bytes


def test_read_channel_selects_from_successive_frames():
    spi = FakeSPI([_frame([10] * 8), _frame([20] * 8)])
    adc = ADS131M08(spi=spi)

    samples = adc.read(3, 2)

    assert samples == pytest.approx([10 * adc.lsb_volts, 20 * adc.lsb_volts])


def test_read_rejects_out_of_range_channel():
    adc = ADS131M08(spi=FakeSPI([]))
    with pytest.raises(ValueError):
        adc.read(8, 1)


def test_command_encodes_opcode():
    spi = FakeSPI([[]])
    adc = ADS131M08(spi=spi)

    adc.command(adc.CMD_WAKEUP)

    assert spi.sent[0] == [0x00, 0x00, 0x33]


def test_read_register_uses_rreg_then_null():
    spi = FakeSPI([_frame([0] * 8), [0x00, 0x12, 0x34]])
    adc = ADS131M08(spi=spi)

    assert adc.read_register(0x02) == 0x1234
    # RREG: 1010 0000 | адрес << 7
    assert spi.sent[0] == _word(ADS131M08.CMD_RREG | (0x02 << 7))
    assert spi.sent[1] == _word(ADS131M08.CMD_NULL)


def test_write_register_encodes_opcode_and_value():
    spi = FakeSPI([])
    adc = ADS131M08(spi=spi)

    adc.write_register(0x01, 0xBEEF)

    assert spi.sent[0] == _word(ADS131M08.CMD_WREG | (0x01 << 7)) + _word(0xBEEF)


def test_satisfies_adc_protocol():
    adc = ADS131M08(spi=FakeSPI([_frame([5] * 8)]))
    assert hasattr(adc, "read") and hasattr(adc, "close")
    assert isinstance(adc.read(0, 1), np.ndarray)
