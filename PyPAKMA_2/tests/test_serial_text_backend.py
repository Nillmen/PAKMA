# -*- coding: utf-8 -*-
"""Tests cho backend Generic Serial (SerialTextDev + MeasleManager + dialog)."""
import pytest

from measle.dev.serial_text_dev import (
    SerialTextDev, parse_serial_line, channel_index_from_name,
    CHANNEL_PREFIX, TIME_CHANNEL,
)
from measle.measle_manager import (
    MeasleManager, BACKEND_SERIAL, BACKEND_SYNTHETIC, BACKEND_LABPRO,
)


class FakeSerial:
    def __init__(self, port="COM9", baudrate=9600, timeout=0.1, **kwargs):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.buf = bytearray()
        self.closed = False

    @property
    def in_waiting(self):
        return len(self.buf)

    def read(self, n):
        data = bytes(self.buf[:n])
        del self.buf[:n]
        return data

    def write(self, data):
        return len(data)

    def reset_input_buffer(self):
        self.buf.clear()

    def close(self):
        self.closed = True

    def feed(self, data: bytes):
        self.buf.extend(data)


def make_dev(monkey_factory=None):
    holder = {}

    def factory(**kwargs):
        holder["ser"] = FakeSerial(**kwargs)
        return holder["ser"]

    dev = SerialTextDev(port="COM9", baudrate=115200, serial_factory=factory)
    return dev, holder


def test_parse_serial_line():
    assert parse_serial_line("1.5, 2.5, 3.0") == [1.5, 2.5, 3.0]
    assert parse_serial_line("1.5;2.5\t3") == [1.5, 2.5, 3.0]
    assert parse_serial_line("v1=1.25 v2=-2.5") == [1.25, -2.5]
    assert parse_serial_line("# header") == []
    assert parse_serial_line("abc, xyz") == []
    assert parse_serial_line("") == []


def test_channel_index_from_name():
    assert channel_index_from_name(f"{CHANNEL_PREFIX}1") == 0
    assert channel_index_from_name(f"{CHANNEL_PREFIX}8") == 7
    assert channel_index_from_name(f"{CHANNEL_PREFIX}99") == -1
    assert channel_index_from_name("LabPro:Channel#1") == -1


def test_serial_dev_connect_and_read():
    dev, holder = make_dev()
    assert dev.connect() is True
    assert dev.is_available() is True
    ser = holder["ser"]
    assert ser.port == "COM9" and ser.baudrate == 115200

    dev.define_measurement([f"{CHANNEL_PREFIX}1", f"{CHANNEL_PREFIX}2"])
    assert dev.start_measurement(100.0) is True

    ser.feed(b"1.5, 2.5\n")
    assert dev.get_measurement() == [1.5, 2.5]

    # Nhieu dong -> lay frame moi nhat
    ser.feed(b"0.1,0.2\n1.0,2.0\n")
    assert dev.get_measurement() == [1.0, 2.0]

    # Frame khong day du -> kenh thieu = 0.0
    ser.feed(b"7.0\r")
    assert dev.get_measurement() == [7.0, 0.0]

    # Frame do dang -> giu frame cu
    ser.feed(b"3.0,")
    assert dev.get_measurement() == [7.0, 0.0]
    ser.feed(b" 4.0\r")
    assert dev.get_measurement() == [3.0, 4.0]

    # Kenh time -> 0.0
    dev.define_measurement([TIME_CHANNEL])
    assert dev.get_measurement() == [0.0]

    dev.disconnect()
    assert ser.closed is True
    assert dev.is_available() is False


def test_serial_dev_start_requires_connection():
    dev = SerialTextDev(port="COM9")
    assert dev.start_measurement(100.0) is False


def test_serial_dev_connect_failure_returns_false():
    def bad_factory(**kwargs):
        raise OSError("no such port")

    dev = SerialTextDev(port="COM99", serial_factory=bad_factory)
    assert dev.connect() is False
    assert dev.is_available() is False


def test_manager_channel_mapping_from_labpro_names():
    dev, holder = make_dev()
    assert dev.connect() is True
    dev.start_measurement(100.0)

    mgr = MeasleManager()
    mgr.attach_device(dev)
    assert mgr.backend_name() == BACKEND_SERIAL
    # Ten kenh .pap cu (LabPro:Channel#N) phai map sang Serial:Channel#N
    assert mgr.define_measurement(["LabPro:Channel#1", "LabPro:Channel#3"]) is True
    holder["ser"].feed(b"10.0, 20.0, 30.0\n")
    assert mgr.get_measurement() == [10.0, 30.0]


def test_manager_set_backend_serial_falls_back_to_synthetic():
    mgr = MeasleManager()
    used = mgr.set_backend(BACKEND_SERIAL, port="__NO_SUCH_PORT__", baudrate=9600)
    assert used == BACKEND_SYNTHETIC
    assert mgr.backend_name() == BACKEND_SYNTHETIC


def test_dialog_has_serial_backend(qtbot):
    from gui.dlg.measle_setup_dialog import MeasleSetupDialog

    dlg = MeasleSetupDialog(manager=MeasleManager())
    qtbot.addWidget(dlg)
    idx = dlg.combo_backend.findData(BACKEND_SERIAL)
    assert idx >= 0
    dlg.combo_backend.setCurrentIndex(idx)
    assert dlg.btn_connect.isEnabled() is True
    assert dlg.edit_port.isEnabled() is True
    assert dlg.combo_baud.isEnabled() is True
    # Quay lai synthetic -> tat cong / connect
    idx_syn = dlg.combo_backend.findData(BACKEND_SYNTHETIC)
    dlg.combo_backend.setCurrentIndex(idx_syn)
    assert dlg.btn_connect.isEnabled() is False
    dlg.close()
