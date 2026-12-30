# SPDX-License-Identifier: GPL-3.0-or-later
"""Acesso DFU mínimo, adaptado do ipwndfu de axi0mX para Python 3."""
import ctypes.util
import time
import usb
import usb.backend.libusb1
import usb.util

MAX_PACKET_SIZE = 0x800


def serial_number(device, timeout=5.0):
    start = time.monotonic()
    while True:
        try:
            return device.serial_number
        except ValueError:
            if time.monotonic() - start >= timeout:
                raise RuntimeError('Descrição serial USB indisponível após reenumeração') from None
            time.sleep(0.05)


def acquire_device(timeout=5.0, match=None, fatal=True):
    backend = usb.backend.libusb1.get_backend(find_library=lambda _: ctypes.util.find_library('usb-1.0'))
    if backend is None:
        raise RuntimeError('Biblioteca libusb-1.0 não encontrada')
    start = time.monotonic()
    while True:
        devices = list(usb.core.find(find_all=True, idVendor=0x05AC, idProduct=0x1227, backend=backend))
        for device in devices:
            try:
                serial = serial_number(device)
            except RuntimeError:
                continue
            if match is None or match in serial:
                return device
        if time.monotonic() - start >= timeout:
            if fatal:
                raise RuntimeError('Nenhuma Apple TV em SecureROM DFU 05ac:1227')
            return None
        time.sleep(0.01)


def release_device(device):
    usb.util.dispose_resources(device)


def reset_counters(device):
    assert device.ctrl_transfer(0x21, 4, 0, 0, 0, 1000) == 0


def usb_reset(device):
    try:
        device.reset()
    except usb.core.USBError:
        pass


def send_data(device, data):
    data = bytes(data)
    for index in range(0, len(data), MAX_PACKET_SIZE):
        part = data[index:index + MAX_PACKET_SIZE]
        assert device.ctrl_transfer(0x21, 1, 0, 0, part, 5000) == len(part)


def public_identity(serial):
    """Preserva somente os campos técnicos, não ECID/serial individual."""
    result = {}
    for pair in serial.split():
        for key in ('CPID', 'CPRV', 'SRTG', 'PWND'):
            if pair.startswith(key + ':'):
                result[key] = pair.split(':', 1)[1]
    return result
