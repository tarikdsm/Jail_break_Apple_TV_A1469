/* SPDX-License-Identifier: GPL-2.0-or-later */
#ifndef J33I_S5L_FE_LAB_H
#define J33I_S5L_FE_LAB_H

#include "exec/memory.h"
#include "hw/irq.h"

/* Fixed, in-machine loopback. There is no host network interface. */
typedef struct S5LFeLab {
    MemoryRegion io;
    MemoryRegion *ram;
    hwaddr ram_base, ram_size;
    qemu_irq irq;
    const uint32_t *gate;
    bool lost_irq;

    uint32_t reg[0x200 / 4];
    uint16_t phy[32];
    uint16_t mmd_addr, wucsr, mcfgr;
    unsigned tx, rx;
    struct {
        uint32_t mdio_reads, mdio_writes;
        uint32_t tx_packets, rx_packets, no_buffer, rejected;
        uint32_t tx_bytes, rx_bytes, gated, last_error, irq_skipped;
    } stats;
} S5LFeLab;

void s5l_fe_lab_init(S5LFeLab *s, Object *owner, MemoryRegion *ram,
                     hwaddr ram_base, const uint32_t *gate, qemu_irq irq,
                     bool lost_irq);
void s5l_fe_lab_reset(S5LFeLab *s);
uint32_t s5l_fe_lab_stat(const S5LFeLab *s, hwaddr off);

#endif
