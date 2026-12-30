#!/usr/bin/env python3
"""Testes determinísticos da placa virtual j33i-lab, sem executar um convidado."""

import argparse
import binascii
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import select
import shlex
import socket
import struct
import subprocess
import sys
import traceback


ROOT = Path(__file__).resolve().parents[2]
QEMU = ROOT / ".trabalho/fase2/qemu"
BIN = QEMU / "build/qemu-system-arm"
MODEL = ROOT / "fase2/emulador/j33i-lab.c"
LOGS = ROOT / "fase2/registros"
LAB, UART, L2, PMGR, AIC = 0x10000000, 0x32500000, 0x3E000000, 0x3F100000, 0x3F200000
WDT = PMGR + 0x3020
FE = 0x3B000000
TX, RX = 0x81000000, 0x81001000
TXDATA, RXDATA = 0x81100000, 0x81200000
OWN = 1 << 31
MASK = 0xFFFFFFFF
TIMEOUT = 5


def utc():
    return dt.datetime.now(dt.timezone.utc)


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


class Bench:
    def __init__(self, log, summary, options):
        self.log = log
        self.summary = summary
        self.options = options
        self.irq0 = False
        self.ns = 0

    def note(self, msg):
        print(utc().isoformat(), msg, file=self.log, flush=True)

    def run(self):
        env = os.environ.copy()
        env["LD_LIBRARY_PATH"] = os.pathsep.join(str(d) for d in (
            QEMU / "deps/usr/lib/x86_64-linux-gnu",
            ROOT / ".trabalho/host/usr/lib/x86_64-linux-gnu",
        ))
        monitor, peer = socket.socketpair()
        with monitor, peer:
            monitor.settimeout(TIMEOUT)
            fd = peer.fileno()
            machine = "j33i-lab" + (",fe-loopback=on" if self.options.fe_loopback else "")
            if self.options.fe_lost_irq:
                machine += ",fe-lost-irq=on"
            cmd = [str(BIN), "-machine", machine, "-accel", "qtest",
                   "-m", f"{self.options.ram_mib}M",
                   "-nodefaults", "-display", "none", "-serial", "null",
                   "-nic", "none", "-qtest", "stdio", "-qtest-log", "/dev/null",
                   "-chardev", f"socket,id=ctrl,fd={fd}", "-mon", "chardev=ctrl,mode=control"]
            self.note(f"LD_LIBRARY_PATH={env['LD_LIBRARY_PATH']}")
            self.note(shlex.join(cmd))
            with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=self.log, pass_fds=(fd,), bufsize=0,
                                  env=env, cwd=ROOT) as self.vm:
                peer.close()
                try:
                    with monitor.makefile("rwb", buffering=0) as self.monitor:
                        self.exercise()
                    self.expect("código de saída", self.vm.wait(TIMEOUT), 0)
                finally:
                    if self.vm.poll() is None:
                        self.vm.kill()
                    self.summary["saida_qemu"] = self.vm.wait(TIMEOUT)

    def qmp_read(self):
        line = self.monitor.readline()
        if not line:
            raise EOFError("QMP encerrou a conexão")
        self.note("QMP < " + line.decode().strip())
        return json.loads(line)

    def qmp(self, command):
        self.note("QMP > " + command)
        self.monitor.write(json.dumps({"execute": command}).encode() + b"\n")
        reply = self.qmp_read()
        if "return" not in reply:
            raise RuntimeError(f"resposta QMP inesperada para {command}: {reply}")
        return reply["return"]

    def expect(self, name, got, want):
        if got != want:
            raise AssertionError(f"{name}: obtido {got!r}, esperado {want!r}")
        self.summary["verificacoes"] += 1

    def group(self, name):
        self.note("INÍCIO " + name)
        self.summary["grupos"][name] = "em andamento"
        getattr(self, name)()
        self.summary["grupos"][name] = "ok"
        self.note("OK " + name)

    def cmd(self, request):
        self.note("qtest > " + request)
        self.vm.stdin.write(request.encode() + b"\n")
        self.summary["comandos_qtest"] += 1
        while True:
            ready, _, _ = select.select([self.vm.stdout], [], [], TIMEOUT)
            if not ready:
                raise TimeoutError(request)
            reply = self.vm.stdout.readline().decode().strip()
            self.note("qtest < " + reply)
            if reply.startswith("IRQ "):
                _, edge, line = reply.split()
                self.expect("linha de CPU", line, "0")
                self.irq0 = edge == "raise"
                self.summary["bordas_irq0"][edge] += 1
                continue
            if reply == "OK" or reply.startswith("OK "):
                return reply[2:].strip()
            raise RuntimeError(f"resposta qtest inesperada para {request}: {reply!r}")

    def check(self, address, want):
        got = int(self.cmd(f"readl {address:#x}"), 0)
        self.expect(f"MMIO {address:#010x}", hex(got), hex(want))

    def write(self, address, value):
        self.cmd(f"writel {address:#x} {value:#x}")

    def put(self, address, data):
        self.cmd(f"write {address:#x} {len(data)} 0x{data.hex()}")

    def compare(self, address, data):
        received = self.cmd(f"read {address:#x} {len(data)}")
        self.expect(f"RAM {address:#010x}", received, "0x" + data.hex())

    def step(self, delta):
        self.ns += delta
        self.expect("tempo virtual em ns", int(self.cmd(f"clock_step {delta}")), self.ns)

    def exercise(self):
        self.summary["qemu"] = self.qmp_read()["QMP"]["version"]
        self.qmp("qmp_capabilities")
        cpus = self.qmp("query-cpus-fast")
        self.expect("número de processadores", len(cpus), 1)
        self.expect("ordem de bytes", self.cmd("endianness"), "little")
        self.cmd("irq_intercept_in " + cpus[0]["qom-path"])
        for group in ("memoria_e_cache", "pmgr", "temporizador", "interrupcoes",
                      "serial", "contadores", "compensacao_wdt", "reinicio"):
            self.group(group)
        if self.options.fe_loopback:
            for group in ("mdio", "quadros", "limites_dma"):
                self.group(group)
        else:
            self.check(LAB + 0x28, 0)
        self.group("desligamento")

    def memoria_e_cache(self):
        self.top = 0x80000000 + (self.options.ram_mib << 20)
        for addr, word in ((0x80000000, 0x01234567), (self.top - 4, 0x89ABCDEF)):
            self.write(addr, word)
            self.check(addr, word)
        self.check(0x80000000, 0x01234567)
        self.check(L2, 0x410000C8)
        self.write(L2 + 0x100, 1)
        self.check(L2 + 0x100, 1)
        self.check(AIC + 4, 192)
        self.check(AIC + 0x2000, 0)
        self.check(AIC + 0x5000, 0)
        self.check(WDT, 0)

    def pmgr(self):
        self.check(PMGR + 8, 0xA0000000)
        self.check(PMGR + 0x300, 0)
        for i, word in enumerate((0x01220002, 0x00210141, 0x21, 0)):
            self.write(PMGR + 0x220 + i * 4, word)
            self.check(PMGR + 0x220 + i * 4, word)
        self.write(PMGR + 0x38, 0x40000001)
        self.check(PMGR + 0x38, 1)
        self.write(PMGR + 0x300, 0x00FF0002)
        self.check(PMGR + 0x300, 2)
        for index in range(128):
            gate = PMGR + 0x1008 + index * 4
            self.check(gate, 0)
            self.write(gate, 0xF)
            self.check(gate, 0xFF)
        for index in range(128):
            gate = PMGR + 0x1008 + index * 4
            self.check(gate, 0xFF)
            self.write(gate, 0xF0)
            self.check(gate, 0)
        self.check(LAB + 0x1C, 256)

    def temporizador(self):
        self.write(AIC + 0x10, 0xE0000001)
        self.check(AIC + 0x5010, 0xE)
        self.write(AIC + 0x2014, MASK)
        self.write(AIC + 0x2010, 0xF)
        self.write(AIC + 0x2018, 1)
        self.write(AIC + 0x2014, 24000)
        self.write(AIC + 0x2020, 2)
        self.check(AIC + 0x5014, 24000)
        self.step(999999)
        self.check(AIC + 0x2014, 1)
        self.check(AIC + 0x5004, 0)
        self.expect("antes de 1 ms", self.irq0, False)
        self.step(1)
        self.expect("em 1 ms", self.irq0, True)
        self.check(AIC + 0x20, 24000)
        self.check(WDT, 24000)
        self.check(AIC + 0x5018, 1)
        self.check(LAB + 0x24, 0x70001)
        self.check(AIC + 0x5004, 0x70001)
        self.expect("após aceitar o timer", self.irq0, False)
        self.check(AIC + 0x2004, 0)
        self.check(LAB + 0x10, 1)
        self.write(AIC + 0x5018, 1)
        self.write(AIC + 0x5014, 3)
        self.step(125)
        self.check(AIC + 0x2018, 1)
        self.check(AIC + 0x2004, 0)
        self.write(AIC + 0x5020, 2)
        self.check(AIC + 0x2004, 0x70001)
        self.check(LAB + 0x10, 2)
        self.write(AIC + 0x2018, 1)
        self.write(AIC + 0x2014, 240)
        self.write(AIC + 0x2010, 0xE)
        self.step(20000)
        self.check(AIC + 0x2018, 0)
        self.check(AIC + 0x2014, 240)

    def interrupcoes(self):
        for irq in range(192):
            self.write(AIC + 0x3000 + irq * 4, 1)
        for bank in range(6):
            off = bank * 4
            self.write(AIC + 0x4000 + off, MASK)
            self.check(AIC + 0x2004, 0)
            self.write(AIC + 0x4180 + off, MASK)
            self.expect("IRQ externa aceita", self.irq0, True)
            for bit in range(32):
                self.check(AIC + 0x5004, 0x10000 + bank * 32 + bit)
            self.expect("32 IRQs mascaradas", self.irq0, False)
            self.check(AIC + 0x4100 + off, MASK)
            self.write(AIC + 0x4080 + off, MASK)
            self.check(AIC + 0x4000 + off, 0)
        self.check(LAB + 0x14, 192)

    def serial(self):
        route = AIC + 0x3000 + 4 * 21
        self.write(route, 0)
        self.write(AIC + 0x4180, 1 << 21)
        self.write(UART + 0x38, 0x20)
        self.write(UART, 0x41)
        self.check(AIC + 0x4200, 1 << 21)
        self.expect("linha sem destino", self.irq0, False)
        self.write(route, 1)
        self.expect("PL011 na CPU0", self.irq0, True)
        self.check(AIC + 0x2004, 0x10015)
        self.expect("PL011 mascarada", self.irq0, False)
        self.write(AIC + 0x4180, 1 << 21)
        self.check(AIC + 0x5004, 0x10015)
        self.write(UART + 0x44, 0x20)
        self.write(AIC + 0x4180, 1 << 21)
        self.check(AIC + 0x4200, 0)
        self.check(AIC + 0x5004, 0)
        self.check(LAB + 0x14, 194)
        self.check(LAB + 0x20, 3)  # um estímulo por software e dois por nível

    def contadores(self):
        wrap = ((1 << 32) * 125 + 2) // 3
        self.step(wrap - self.ns - 1)
        self.check(AIC + 0x28, 0)
        self.check(AIC + 0x20, MASK)
        self.check(WDT, MASK)
        self.step(1)
        self.check(AIC + 0x28, 1)
        self.check(AIC + 0x20, 0)
        self.check(WDT, 0)
        self.write(WDT, MASK - 1)
        self.step(125)
        self.check(WDT, 1)
        self.check(AIC + 0x20, 3)

    def check_wdt(self, writes, previous, current, initial, wraps):
        parts = [int(self.cmd(f"readl {LAB + 0x60 + i * 4:#x}"), 0) for i in range(8)]
        count, old_lo, old_hi, now, missed, new_lo, new_hi, rollovers = parts
        old = old_lo + (old_hi << 32)
        new = new_lo + (new_hi << 32)
        self.expect("contagem de escritas", count, writes)
        self.expect("soma dos valores anteriores", old, previous)
        self.expect("WDT corrente", now, current)
        self.expect("notificações antes de qualquer quadro", missed, 0)
        self.expect("soma dos valores escritos", new, initial)
        self.expect("transbordos naturais", rollovers, wraps)
        logical = now + old - new + (rollovers << 32)
        self.expect("WDT recomposto", logical, self.ns * 3 // 125)
        self.check(AIC + 0x20, logical & MASK)
        self.check(AIC + 0x28, logical >> 32)

    def compensacao_wdt(self):
        self.check_wdt(1, 0, 1, MASK - 1, 2)
        self.write(WDT, 0)
        self.write(WDT + 4, 60 * 24000000)
        self.write(WDT + 12, 4)
        for turn in range(1, 7):
            self.step(30_000_000_000)
            self.check(WDT, 720000000)
            self.write(WDT, 0)
            self.write(WDT + 4, 60 * 24000000)
            self.check_wdt(turn + 2, 1 + turn * 720000000, 0, MASK - 1, 2)
        self.write(WDT + 12, 0)
        self.write(WDT, 0x12345678)
        self.check_wdt(9, 4320000001, 0x12345678, MASK - 1 + 0x12345678, 2)
        self.write(WDT, 0)
        self.check_wdt(10, 4320000001 + 0x12345678, 0, MASK - 1 + 0x12345678, 2)
        self.summary["wdt"] = {
            "rearmes_periodicos": 6, "periodo_s": 30, "ticks_periodicos": 4320000000,
            "transbordos_naturais_iniciais": 2, "somatorios_de_64_bits": "ok",
        }

    def reinicio(self):
        self.write(WDT, 0)
        self.write(WDT + 4, 24000)
        self.write(WDT + 12, 4)
        self.step(500000)
        self.write(WDT + 12, 0)
        self.step(1000000)
        self.check(WDT, 36000)
        self.write(WDT, 0)
        self.write(WDT + 12, 4)
        self.step(999999)
        self.check(WDT, 23999)
        self.check(LAB + 0x14, 194)
        self.step(1)
        ev = self.qmp_read()
        self.expect("evento WDT", ev.get("event"), "RESET")
        self.expect("motivo WDT", ev["data"]["reason"], "guest-reset")
        self.summary["evento_reset"] = ev["data"]
        self.check(WDT, 0)
        self.check(WDT + 12, 0)
        self.check(AIC + 0x10, 0)
        self.check(AIC + 0x4100, MASK)
        self.check(LAB + 0x10, 0)
        self.check(LAB + 0x14, 0)
        self.check(LAB + 0x1C, 0)
        for off in range(0x60, 0x80, 4):
            self.check(LAB + off, 0)

    def phy(self, reg, value, write=False, addr=0):
        command = addr | (reg << 5) | (0 if write else 0x400)
        self.write(FE + 0x1A0, command)
        if write:
            self.write(FE + 0x1A4, value)
        self.write(FE + 0x1A0, command | 0x8000)
        self.check(FE + 0x1A0, command)
        if not write:
            self.check(FE + 0x1A4, value)

    def mdio(self):
        self.check(LAB + 0x28, 5)
        self.write(FE, 0x410)
        self.check(LAB + 0x54, 1)
        self.write(PMGR + 0x1144, 15)  # gate 79
        self.check(LAB + 0x28, 7)
        self.check(FE, 0)
        self.phy(2, 0xFFFF, addr=1)
        self.phy(2, 0x0007)
        self.phy(3, 0xC130)
        self.phy(1, 0x782D)
        self.phy(5, 0x41E1)
        self.phy(0, 0x3900, write=True)
        self.phy(1, 0x7809)
        self.phy(0, 0x8000, write=True)
        self.phy(0, 0x3100)
        self.phy(1, 0x782D)
        for addr, value in ((0x8010, 0x4110), (0x8064, 0x0100)):
            self.phy(13, 3, write=True)
            self.phy(14, addr, write=True)
            self.phy(13, 0x4003, write=True)
            self.phy(14, value, write=True)
            self.phy(14, value)
        self.check(LAB + 0x2C, 10)
        self.check(LAB + 0x30, 10)

    def service_fe(self, status):
        self.expect("IRQ 27 pendente", self.irq0, True)
        self.check(AIC + 0x5004, 0x1001B)
        self.expect("IRQ 27 mascarada", self.irq0, False)
        self.check(FE + 8, status)
        self.write(FE + 8, 1)
        self.check(FE + 8, status & ~1)
        self.check(AIC + 0x4200, 1 << 27)
        self.write(FE + 8, status & ~1)
        self.check(AIC + 0x4200, 0)
        self.write(AIC + 0x4180, 1 << 27)
        self.expect("fim da IRQ 27", self.irq0, False)

    @staticmethod
    def packet(index, length):
        # Apenas dados determinísticos no emulador. Ethertype experimental.
        header = bytes.fromhex("02000000000102000000000288b5")
        body = bytes((index + i) % 256 for i in range(length - len(header)))
        return header + body

    def received(self, index, data):
        self.check(RX + 32 * index, len(data) + 4)
        self.compare(RXDATA + 2048 * index, data + struct.pack("<I", binascii.crc32(data)))

    def lost_irq(self):
        self.write(TX + 127 * 32, 0)
        self.write(FE + 0xC, 0x1F1)
        self.write(FE + 0x14, 1)
        self.check(TX + 126 * 32, 0)
        self.check(RX + 126 * 32, 1514 + 4)
        self.check(FE + 8, 0)
        self.check(LAB + 0x50, 0x7F007F)
        self.check(LAB + 0x70, 127)
        self.expect("ausência deliberada de IRQ", self.irq0, False)
        self.step(5_100_000_000)
        self.write(FE + 0x14, 1)
        self.check(FE + 8, 0)
        self.check(LAB + 0x34, 127)
        self.check(LAB + 0x38, 127)
        self.check(LAB + 0x5C, 0)
        self.expect("consulta sem novo trabalho", self.irq0, False)
        self.write(FE + 0xC, 0)
        self.write(TX + 127 * 32, OWN)
        self.summary["supressao_irq"] = {
            "quadros_sem_aviso": 127, "reconsulta_sem_trabalho": "sem notificação",
            "escopo": "Comportamento do modelo. A recuperação Linux exige ensaio com kernel.",
        }

    def quadros(self):
        self.write(AIC + 0x10, 0xE0000001)
        self.write(AIC + 0x3000 + 4 * 27, 1)
        self.write(AIC + 0x4180, 1 << 27)
        self.write(FE, 1)
        self.write(FE, 0x410)
        self.write(FE + 0x100, 5)
        self.write(FE + 0x104, 9)
        self.write(FE + 0x108, 0x19)
        self.write(FE + 0x10C, 1522)
        self.write(FE + 0x1C, TX)
        self.write(FE + 0x20, RX)
        self.write(FE + 4, 3)
        self.check(LAB + 0x28, 15)
        sizes = [60] * 124 + [256, 257, 1514, 1518]
        for i, size in enumerate(sizes):
            self.put(TXDATA + i * 2048, self.packet(i, size))
            self.put(TX + i * 32, struct.pack("<IIII", OWN, 0xE2000000 | size,
                     TXDATA + i * 2048, TX + ((i + 1) % 128) * 32))
            self.put(RX + i * 32, struct.pack("<IIII", OWN,
                     1536 | (1 << 26 if i == 127 else 0), RXDATA + i * 2048, 0))
        if self.options.fe_lost_irq:
            self.lost_irq()
        self.write(FE + 0x14, 1)
        self.expect("máscara do MAC", self.irq0, False)
        self.check(FE + 8, 0x11)
        self.write(FE + 0xC, 0x1F1)
        self.service_fe(0x11)
        self.check(LAB + 0x50, 0)  # ambos os anéis voltaram ao início
        for i, size in enumerate(sizes):
            self.check(TX + i * 32, 0)
            self.received(i, self.packet(i, size))
        self.write(TX, OWN)
        self.write(FE + 0x14, 1)
        self.service_fe(0x21)
        self.check(LAB + 0x50, 0x10000)
        self.write(RX, OWN)
        self.write(TX + 32, OWN)
        self.write(FE + 0x14, 1)
        self.service_fe(0x11)
        self.received(0, self.packet(1, 60))
        self.check(LAB + 0x50, 0x20001)
        self.check(LAB + 0x34, 130)
        self.check(LAB + 0x38, 129)
        self.check(LAB + 0x3C, 1)
        self.check(LAB + 0x40, 0)
        self.check(LAB + 0x44, sum(sizes) + 120)
        self.check(LAB + 0x48, sum(sizes) + 60)
        self.check(LAB + 0x4C, 5)
        self.check(LAB + 0x5C, 3)
        self.check(LAB + 0x70, 127 if self.options.fe_lost_irq else 0)
        self.summary["quadros"] = {
            "tx": 130, "rx_comparados_com_fcs": 129, "sem_descritor_rx": 1,
            "comprimentos_sem_fcs": sorted(set(sizes)), "acks_irq27": 3,
        }

    def limites_dma(self):
        # Somente endereços da placa virtual. Todas as condições de erro
        # devem preservar os descritores e a área sentinela na RAM de teste.
        self.write(FE + 0xC, 0)
        self.write(TX, OWN)
        self.write(RX, OWN)
        self.write(RXDATA, 0x12345678)
        invalid = [
            ("base desalinhada", FE + 0x1C, TX + 4, TX, 1),
            ("anel após a RAM", FE + 0x20, self.top, RX, 1),
            ("anel parcialmente na RAM", FE + 0x20, self.top - 32, RX, 1),
            ("anéis coincidentes", FE + 0x20, TX, RX, 1),
            ("tamanho TX curto", TX + 4, 0xE200003B, 0xE200003C, 2),
            ("tamanho TX longo", TX + 4, 0xE20005EF, 0xE200003C, 2),
            ("elo inesperado", TX + 12, TX, TX + 32, 2),
            ("TX antes da RAM", TX + 8, 0x7FFFFFFC, TXDATA, 3),
            ("TX na área do anel", TX + 8, RX, TXDATA, 3),
            ("capacidade RX", RX + 4, 32, 1536, 4),
            ("fim prematuro do anel", RX + 4, 0x4000600, 1536, 4),
            ("RX parcialmente na RAM", RX + 8, self.top - 32, RXDATA, 5),
            ("TX e RX sobrepostos", RX + 8, TXDATA, RXDATA, 5),
        ]
        self.write(FE + 0x1C, TX)
        self.write(FE + 0x20, RX)
        for name, address, bad, good, reason in invalid:
            self.note(name)
            self.write(address, bad)
            self.write(FE + 0x14, 1)
            self.check(FE + 8, 0x40)
            self.check(LAB + 0x58, reason)
            self.check(TX, OWN)
            self.check(RX, OWN)
            self.check(RXDATA, 0x12345678)
            self.write(address, good)
            self.write(FE + 8, 0x40)
        self.check(LAB + 0x40, len(invalid))
        self.check(LAB + 0x50, 0)
        self.summary["rejeicoes_esperadas_dma"] = [x[0] for x in invalid]
        self.write(FE + 0x14, 1)
        self.received(0, self.packet(0, 60))
        self.check(LAB + 0x50, 0x10001)
        self.check(LAB + 0x34, 131)
        self.check(LAB + 0x38, 130)
        self.write(FE, 1)
        self.check(LAB + 0x70, 127 if self.options.fe_lost_irq else 0)
        self.summary["recuperacao_dma"] = "ok"

    def desligamento(self):
        self.write(LAB, 1)
        ev = self.qmp_read()
        self.expect("evento de desligamento", ev.get("event"), "SHUTDOWN")
        self.expect("motivo", ev["data"]["reason"], "guest-shutdown")
        self.summary["evento_desligamento"] = ev["data"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fe-loopback", action="store_true",
                        help="ativa o MAC de laboratório e os testes de MDIO e DMA em RAM")
    parser.add_argument("--fe-lost-irq", action="store_true",
                        help="suprime 127 notificações no MAC virtual e confere a retomada")
    parser.add_argument("--ram-mib", type=int, default=512, choices=(496, 512))
    options = parser.parse_args()
    if options.fe_lost_irq and not options.fe_loopback:
        parser.error("--fe-lost-irq requer --fe-loopback")
    started = utc()
    name = "qtest-" + started.strftime("%Y%m%dT%H%M%S%fZ")
    LOGS.mkdir(exist_ok=True)
    log = LOGS / (name + ".log")
    report = LOGS / (name + ".json")
    summary = {
        "inicio_utc": started.isoformat(), "resultado": "falha",
        "opcoes": vars(options),
        "alcance": "Somente QEMU j33i-lab, acelerador qtest, sem kernel nem hardware físico",
        "log": log.name, "comandos_qtest": 0, "verificacoes": 0, "grupos": {},
        "bordas_irq0": {"raise": 0, "lower": 0}, "sha256": {},
    }
    with log.open("x", encoding="utf-8") as out:
        try:
            for path in (Path(__file__).resolve(), BIN):
                summary["sha256"][str(path.relative_to(ROOT))] = sha(path)
            for source in (MODEL, MODEL.with_name("s5l-fe-lab.c"), MODEL.with_name("s5l-fe-lab.h")):
                copy = QEMU / "src/hw/arm" / source.name
                for path in (source, copy):
                    summary["sha256"][str(path.relative_to(ROOT))] = sha(path)
                if sha(source) != sha(copy):
                    raise RuntimeError(f"{source.name} difere da cópia de compilação")
            Bench(out, summary, options).run()
            summary["resultado"] = "ok"
        except Exception as exc:
            summary["erro"] = f"{type(exc).__name__}: {exc}"
            traceback.print_exc(file=out)
        finally:
            summary["fim_utc"] = utc().isoformat()
    summary["sha256"][str(log.relative_to(ROOT))] = sha(log)
    with report.open("x", encoding="utf-8") as out:
        json.dump(summary, out, ensure_ascii=False, indent=2)
        out.write("\n")
    print(report.relative_to(ROOT), summary["resultado"], summary.get("erro", ""))
    return 0 if summary["resultado"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
