#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Testes offline do carregador; nunca abre um dispositivo USB."""
from pathlib import Path
import struct
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'fase3/scripts'))
import checkm8
import usbexec


class FakeExec(usbexec.PwnedUSBDevice):
    def __init__(self):
        self.requests = []

    def command(self, request_data, response_length):
        self.requests.append((request_data, response_length))
        if request_data.startswith(usbexec.EXEC_MAGIC):
            return usbexec.DONE_MAGIC + struct.pack('<Q', 0x12345678 ^ 0xA1469003)
        length = request_data[16:20] and struct.unpack_from('<I', request_data, 20)[0]
        return usbexec.DONE_MAGIC + bytes(8) + bytes(length - 16)


class Unitarios(unittest.TestCase):
    def test_payload_s5l8947x(self):
        data = checkm8.payload()
        self.assertEqual(len(data), 676)
        self.assertLessEqual(len(data), 0x180 + 0x140)
        self.assertEqual(data[0x180:0x184], bytes.fromhex('dff800f0'))
        self.assertNotIn(struct.pack('<I', 0xBAD00001), data)

    def test_memc_layout(self):
        cmd = usbexec.PwnedUSBDevice.cmd_memcpy(0x8FE00000, 0x3400001C, 0x20000)
        self.assertEqual(len(cmd), 28)
        self.assertEqual(cmd[:8], b'cmemcmem')
        self.assertEqual(struct.unpack_from('<3I', cmd, 16), (0x8FE00000, 0x3400001C, 0x20000))

    def test_exec_e_retorno(self):
        dev = FakeExec()
        retval, extra = dev.execute(0, 0x34010001, 0x12345678)
        self.assertEqual(retval, 0x12345678 ^ 0xA1469003)
        self.assertEqual(extra, b'')
        request, response = dev.requests[0]
        self.assertEqual(response, 16)
        self.assertEqual(request[:8], b'cexecexe')
        self.assertEqual(struct.unpack_from('<I', request, 8)[0], 0x34010001)
        self.assertEqual(struct.unpack_from('<I', request, 16)[0], 0x12345678)

    def test_limite_de_escrita(self):
        dev = FakeExec()
        with self.assertRaises(ValueError):
            dev.write_memory(0x80000000, bytes(usbexec.MAX_COMMAND - 27))

    def test_sonda_compilada(self):
        blob = (ROOT/'fase3/saida/sonda-thumb.bin').read_bytes()
        self.assertEqual(len(blob), 14)
        self.assertEqual(blob.hex(), '49f20301caf2461180ea01007047')
        text = (ROOT/'fase3/saida/sonda-thumb.objdump.txt').read_text()
        for instruction in ('movw', 'movt', 'eor.w', 'bx'):
            self.assertIn(instruction, text)

    def test_boot_exige_confirmacao(self):
        run = subprocess.run([sys.executable, str(ROOT/'fase3/scripts/carregador.py'), 'boot'],
                             capture_output=True, text=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertIn('--confirmar', run.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
