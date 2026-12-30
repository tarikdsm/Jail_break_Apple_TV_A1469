# SPDX-License-Identifier: GPL-3.0-or-later
"""Comandos memc/exec da SecureROM S5L8947X, derivados do ipwndfu."""
import struct
import dfu

EXEC_MAGIC = b'execexec'[::-1]
DONE_MAGIC = b'donedone'[::-1]
MEMC_MAGIC = b'memcmemc'[::-1]
USB_READ_LIMIT = 0x8000
CMD_TIMEOUT = 5000
MAX_COMMAND = 0x2C000


class PwnedUSBDevice:
    def __init__(self):
        device = dfu.acquire_device()
        self.serial_number = dfu.serial_number(device)
        dfu.release_device(device)
        if not self.serial_number.startswith('CPID:8947 CPRV:00 '):
            raise RuntimeError('Dispositivo não é S5L8947X CPRV 00')
        if 'SRTG:[iBoot-1458.2]' not in self.serial_number or 'PWND:[checkm8]' not in self.serial_number:
            raise RuntimeError('SecureROM iBoot-1458.2 com PWND:[checkm8] é obrigatória')
        info = self.read_memory(0x3F000200, 0x100)
        expected = (b'SecureROM for s5l8947xsi, Copyright 2011, Apple Inc.'.ljust(0x40, b'\0') +
                    b'RELEASE'.ljust(0x40, b'\0') + b'iBoot-1458.2'.ljust(0x80, b'\0'))
        if info != expected:
            raise RuntimeError('Identificação da SecureROM divergente')

    @staticmethod
    def identity():
        device = dfu.acquire_device()
        try:
            return dfu.public_identity(dfu.serial_number(device))
        finally:
            dfu.release_device(device)

    @staticmethod
    def cmd_data_address(index):
        return 0x34000000 + 16 + index * 4

    @staticmethod
    def cmd_memcpy(dest, src, length):
        return struct.pack('<8s8x3I', MEMC_MAGIC, dest, src, length)

    def command(self, request_data, response_length):
        assert 0 <= response_length <= USB_READ_LIMIT
        assert len(request_data) <= MAX_COMMAND
        device = dfu.acquire_device()
        try:
            if self.serial_number != dfu.serial_number(device):
                raise RuntimeError('A unidade USB mudou entre os comandos')
            dfu.send_data(device, bytes(16))
            device.ctrl_transfer(0x21, 1, 0, 0, 0, 100)
            device.ctrl_transfer(0xA1, 3, 0, 0, 6, 100)
            device.ctrl_transfer(0xA1, 3, 0, 0, 6, 100)
            dfu.send_data(device, request_data)
            if response_length == 0:
                response = device.ctrl_transfer(0xA1, 2, 0xFFFF, 0, 1, CMD_TIMEOUT).tobytes()[1:]
            else:
                response = device.ctrl_transfer(0xA1, 2, 0xFFFF, 0, response_length, CMD_TIMEOUT).tobytes()
        finally:
            dfu.release_device(device)
        if len(response) != response_length:
            raise RuntimeError('Resposta USB com tamanho divergente')
        return response

    def read_memory(self, address, length):
        data = b''
        while len(data) < length:
            part = min(length - len(data), USB_READ_LIMIT - 16)
            response = self.command(self.cmd_memcpy(self.cmd_data_address(0), address + len(data), part), 16 + part)
            if response[:8] != DONE_MAGIC:
                raise RuntimeError('Resposta memc sem marcador done')
            data += response[16:]
        return data

    def write_memory(self, address, data):
        data = bytes(data)
        if len(data) + 28 > MAX_COMMAND:
            raise ValueError('Bloco memc excede a janela da SecureROM')
        self.command(self.cmd_memcpy(address, self.cmd_data_address(3), len(data)) + data, 0)

    def execute(self, response_length, *args):
        command = b''
        for i, arg in enumerate(args):
            if isinstance(arg, int):
                command += struct.pack('<I', arg)
            elif isinstance(arg, bytes) and i == len(args) - 1:
                command += arg
            else:
                raise TypeError('Argumento exec inválido na posição %d' % i)
            if i == 0:
                command += bytes(4)
        response = self.command(EXEC_MAGIC + command, 16 + response_length)
        done, retval = struct.unpack('<8sQ', response[:16])
        if done != DONE_MAGIC:
            raise RuntimeError('Resposta exec sem marcador done')
        return retval, response[16:]
