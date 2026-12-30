/* SPDX-License-Identifier: GPL-2.0-or-later */
/*
 * S5L Fast Ethernet driver fixture for j33i-lab, QEMU 8.2.2.
 *
 * Interface inferred from the public Linux s5l_fe and smsc PHY drivers.
 * Only their synchronous, one-buffer, 128-element rings are supported.
 * No NIC backend, network socket, external frames or physical device.
 * Every transfer must lie in the one guest RAM region supplied by the board.
 */

#include "qemu/osdep.h"
#include <zlib.h>
#include "qemu/bswap.h"
#include "qemu/rcu.h"
#include "exec/address-spaces.h"
#include "s5l-fe-lab.h"

#define FE_BASE         0x3b000000
#define DMA_CFG         0x000
#define DMA_CTL         0x004
#define DMA_STATUS      0x008
#define DMA_ENABLE      0x00c
#define DMA_TX_POLL     0x014
#define DMA_RX_POLL     0x018
#define DMA_TX_BASE     0x01c
#define DMA_RX_BASE     0x020
#define MAC_GLOBAL      0x100
#define MAC_TX_CTL      0x104
#define MAC_RX_CTL      0x108
#define MAC_MAX_FRAME   0x10c
#define MAC_MDIO_CTL    0x1a0
#define MAC_MDIO_DATA   0x1a4
#define MAC_STATUS      0x1e0
#define MDIO_START      (1u << 15)
#define MDIO_READ       (1u << 10)
#define INT_TX          (1u << 0)
#define INT_RX          (1u << 4)
#define INT_NO_BUF      (1u << 5)
#define INT_REJECTED    (1u << 6) /* Lab diagnostic only. */

#define RING_COUNT      128
#define DESC_BYTES      32
#define RING_BYTES      (RING_COUNT * DESC_BYTES)
#define RX_CAPACITY     1536
#define FCS_BYTES       4
#define LEN_MASK        0x3fff
#define OWN             (1u << 31)
#define TX_FLAGS        0xe2000000u /* chain, first, last, request IRQ */
#define RX_EOR          (1u << 26)
#define REG(s, addr)    ((s)->reg[(addr) / 4])

enum {
    FE_BAD_RING = 1, FE_BAD_TX_DESC, FE_BAD_TX_BUFFER,
    FE_BAD_RX_DESC, FE_BAD_RX_BUFFER, FE_IO_FAILED
};

static const MemTxAttrs ram_only = { .memory = 1 };

static bool gate_on(const S5LFeLab *s)
{
    return (*s->gate & 0xf0) == 0xf0;
}

static bool phy_up(const S5LFeLab *s)
{
    return !(s->phy[0] & 0x0c00); /* power down or isolate */
}

static bool mac_enabled(const S5LFeLab *s)
{
    return (REG(s, DMA_CTL) & 3) == 3 && (REG(s, MAC_TX_CTL) & 1) &&
           (REG(s, MAC_RX_CTL) & 1);
}

static void update_irq(S5LFeLab *s)
{
    qemu_set_irq(s->irq, (REG(s, DMA_STATUS) & REG(s, DMA_ENABLE)) != 0);
}

static void mac_reset(S5LFeLab *s)
{
    memset(s->reg, 0, sizeof(s->reg));
    s->tx = 0;
    s->rx = 0;
    update_irq(s);
}

static void phy_reset(S5LFeLab *s)
{
    /* Clause 22, address 0, synthetic 100BASE-TX full duplex partner. */
    memset(s->phy, 0, sizeof(s->phy));
    s->phy[0] = 0x3100;  /* auto-negotiation, 100, full duplex */
    s->phy[1] = 0x782d;  /* 10/100, link up, negotiation complete */
    s->phy[2] = 0x0007;
    s->phy[3] = 0xc130;  /* LAN8742 ID accepted by Linux smsc.c */
    s->phy[4] = 0x01e1;  /* advertise 10/100 */
    s->phy[5] = 0x41e1;  /* partner advertisement and ACK */
    s->phy[6] = 1;
    s->phy[17] = 2;      /* energy present */
    s->phy[18] = 0xe0;   /* all capable, station address 0 */
    s->phy[31] = 0x1018; /* negotiation complete, 100/full */
    s->mmd_addr = s->wucsr = s->mcfgr = 0;
}

void s5l_fe_lab_reset(S5LFeLab *s)
{
    mac_reset(s);
    phy_reset(s);
    memset(&s->stats, 0, sizeof(s->stats));
}

/* Two PCS locations touched at PHY setup only. There is no wake-on-LAN. */
static uint16_t *pcs_location(S5LFeLab *s)
{
    if ((s->phy[13] & 0x401f) != 0x4003) {
        return NULL;
    }
    switch (s->mmd_addr) {
    case 0x8010:
        return &s->wucsr;
    case 0x8064:
        return &s->mcfgr;
    default:
        return NULL;
    }
}

static uint16_t phy_read(S5LFeLab *s, unsigned reg)
{
    uint16_t *pcs;

    switch (reg) {
    case 1:
        return phy_up(s) ? s->phy[1] : s->phy[1] & ~0x24;
    case 14:
        pcs = pcs_location(s);
        return pcs ? *pcs : 0;
    default:
        return s->phy[reg];
    }
}

static void phy_write(S5LFeLab *s, unsigned reg, uint16_t val)
{
    uint16_t *pcs;

    switch (reg) {
    case 0:
        if (val & 0x8000) {
            phy_reset(s);
        } else {
            s->phy[0] = val & ~0x200; /* negotiation completes at once */
        }
        break;
    case 1: /* status, identity and partner advertisement are read-only */
    case 2:
    case 3:
    case 5:
    case 6:
    case 31:
        break;
    case 14:
        if (!(s->phy[13] & 0xc000)) {
            s->mmd_addr = val;
        } else if ((pcs = pcs_location(s))) {
            *pcs = val;
        }
        break;
    default:
        s->phy[reg] = val;
    }
}

static void mdio(S5LFeLab *s, uint32_t ctl)
{
    unsigned addr = ctl & 31;
    unsigned reg = (ctl >> 5) & 31;

    REG(s, MAC_MDIO_CTL) = ctl & ~MDIO_START;
    if (!(ctl & MDIO_START)) {
        return;
    }
    if (ctl & MDIO_READ) {
        s->stats.mdio_reads++;
        REG(s, MAC_MDIO_DATA) = addr ? 0xffff : phy_read(s, reg);
    } else {
        s->stats.mdio_writes++;
        if (!addr) {
            phy_write(s, reg, REG(s, MAC_MDIO_DATA));
        }
    }
}

/* Check a complete interval before touching it. No access can target MMIO. */
static bool in_ram(S5LFeLab *s, hwaddr addr, hwaddr len, bool write)
{
    hwaddr offset, span = len;
    MemoryRegion *region;

    if (!len || len > s->ram_size || addr < s->ram_base ||
        addr - s->ram_base > s->ram_size - len) {
        return false;
    }
    region = address_space_translate(&address_space_memory, addr, &offset,
                                     &span, write, ram_only);
    return region == s->ram && offset == addr - s->ram_base && span >= len;
}

static bool overlaps(hwaddr a, hwaddr size_a, hwaddr b, hwaddr size_b)
{
    /* Inputs are 32-bit addresses promoted to hwaddr before addition. */
    return a < b + size_b && b < a + size_a;
}

static bool buffer_valid(S5LFeLab *s, hwaddr addr, hwaddr len, bool write)
{
    return in_ram(s, addr, len, write) &&
           !overlaps(addr, len, REG(s, DMA_TX_BASE), RING_BYTES) &&
           !overlaps(addr, len, REG(s, DMA_RX_BASE), RING_BYTES);
}

static bool read_ram(hwaddr addr, void *buf, size_t size)
{
    return address_space_read(&address_space_memory, addr, ram_only, buf,
                              size) == MEMTX_OK;
}

static bool write_ram(hwaddr addr, const void *buf, size_t size)
{
    return address_space_write(&address_space_memory, addr, ram_only, buf,
                               size) == MEMTX_OK;
}

static void reject(S5LFeLab *s, unsigned reason)
{
    s->stats.rejected++;
    s->stats.last_error = reason;
    REG(s, DMA_STATUS) |= INT_REJECTED;
}

static void poll_tx(S5LFeLab *s)
{
    hwaddr txbase = REG(s, DMA_TX_BASE), rxbase = REG(s, DMA_RX_BASE);
    uint8_t data[RX_CAPACITY];
    unsigned count;
    RCU_READ_LOCK_GUARD();

    if (!mac_enabled(s) || !phy_up(s)) {
        return;
    }
    if (((txbase | rxbase) & (DESC_BYTES - 1)) ||
        !in_ram(s, txbase, RING_BYTES, true) ||
        !in_ram(s, rxbase, RING_BYTES, true) ||
        overlaps(txbase, RING_BYTES, rxbase, RING_BYTES)) {
        reject(s, FE_BAD_RING);
        return;
    }

    /* Bounded linear scan. Never follow a guest-provided pointer chain. */
    for (count = 0; count < RING_COUNT; count++) {
        hwaddr txd = txbase + s->tx * DESC_BYTES;
        hwaddr rxd = rxbase + s->rx * DESC_BYTES;
        unsigned next = (s->tx + 1) % RING_COUNT;
        uint8_t tx[16], rx[16], status[4];
        uint32_t ctrl, len, txbuf, rxbuf, rxctrl;
        uint32_t completion = INT_TX;

        if (!read_ram(txd, tx, sizeof(tx)) || !read_ram(rxd, rx, sizeof(rx))) {
            reject(s, FE_IO_FAILED);
            return;
        }
        if (!(ldl_le_p(tx) & OWN)) {
            return;
        }
        ctrl = ldl_le_p(tx + 4);
        len = ctrl & LEN_MASK;
        txbuf = ldl_le_p(tx + 8);
        if ((ctrl & ~LEN_MASK) != TX_FLAGS || len < 60 || len > 1518 ||
            len + FCS_BYTES > REG(s, MAC_MAX_FRAME) ||
            (uint32_t)ldl_le_p(tx + 12) != txbase + next * DESC_BYTES) {
            reject(s, FE_BAD_TX_DESC);
            return;
        }
        if (!buffer_valid(s, txbuf, len, false)) {
            reject(s, FE_BAD_TX_BUFFER);
            return;
        }
        if (ldl_le_p(rx) & OWN) {
            rxctrl = RX_CAPACITY | (s->rx == RING_COUNT - 1 ? RX_EOR : 0);
            rxbuf = ldl_le_p(rx + 8);
            if ((uint32_t)ldl_le_p(rx + 4) != rxctrl || ldl_le_p(rx + 12)) {
                reject(s, FE_BAD_RX_DESC);
                return;
            }
            if (!buffer_valid(s, rxbuf, RX_CAPACITY, true) ||
                overlaps(rxbuf, RX_CAPACITY, txbuf, len)) {
                reject(s, FE_BAD_RX_BUFFER);
                return;
            }
            if (!read_ram(txbuf, data, len)) {
                reject(s, FE_IO_FAILED);
                return;
            }
            stl_le_p(data + len, crc32(0, data, len));
            stl_le_p(status, len + FCS_BYTES);
            if (!write_ram(rxbuf, data, len + FCS_BYTES) ||
                !write_ram(rxd, status, sizeof(status))) {
                reject(s, FE_IO_FAILED);
                return;
            }
            s->stats.rx_packets++;
            s->stats.rx_bytes += len;
            completion |= INT_RX;
            s->rx = (s->rx + 1) % RING_COUNT;
        } else {
            s->stats.no_buffer++;
            REG(s, DMA_STATUS) |= INT_NO_BUF;
        }
        stl_le_p(status, 0);
        if (!write_ram(txd, status, sizeof(status))) {
            reject(s, FE_IO_FAILED);
            return;
        }
        s->tx = next;
        s->stats.tx_packets++;
        s->stats.tx_bytes += len;
        /*
         * Optional fault fixture. The driver reserves one descriptor.
         * Consume one full software queue without posting completion bits.
         * A doorbell with no new work cannot recover these notifications.
         * Never silence DMA errors or RX starvation. Subsequent frames
         * behave normally, including after a MAC-only reset.
         */
        if (s->lost_irq && s->stats.irq_skipped < RING_COUNT - 1) {
            s->stats.irq_skipped++;
        } else {
            REG(s, DMA_STATUS) |= completion;
        }
    }
}

static uint64_t fe_read(void *opaque, hwaddr off, unsigned size)
{
    S5LFeLab *s = opaque;

    if (!gate_on(s)) {
        s->stats.gated++;
        return 0;
    }
    return off < sizeof(s->reg) ? REG(s, off) : 0;
}

static void fe_write(void *opaque, hwaddr off, uint64_t val, unsigned size)
{
    S5LFeLab *s = opaque;

    if (!gate_on(s)) {
        s->stats.gated++;
        return;
    }
    if (off >= sizeof(s->reg)) {
        return;
    }
    switch (off) {
    case DMA_CFG:
        if (val & 1) {
            mac_reset(s);
        } else {
            REG(s, off) = val;
        }
        break;
    case DMA_STATUS:
    case MAC_STATUS:
        REG(s, off) &= ~val;
        break;
    case DMA_TX_BASE:
        s->tx = 0;
        REG(s, off) = val;
        break;
    case DMA_RX_BASE:
        s->rx = 0;
        REG(s, off) = val;
        break;
    case DMA_TX_POLL:
        if (val & 1) {
            poll_tx(s);
        }
        break;
    case DMA_RX_POLL:
        break; /* No external packets can arrive between TX requests. */
    case MAC_MDIO_CTL:
        mdio(s, val);
        break;
    case MAC_MDIO_DATA:
        REG(s, off) = val & 0xffff;
        break;
    default:
        REG(s, off) = val;
    }
    update_irq(s);
}

static const MemoryRegionOps fe_ops = {
    .read = fe_read,
    .write = fe_write,
    .endianness = DEVICE_LITTLE_ENDIAN,
    .valid = { .min_access_size = 4, .max_access_size = 4 },
};

uint32_t s5l_fe_lab_stat(const S5LFeLab *s, hwaddr off)
{
    switch (off) {
    case 0x28:
        return 1 | (gate_on(s) << 1) | (phy_up(s) << 2) |
               (mac_enabled(s) << 3);
    case 0x2c:
        return s->stats.mdio_reads;
    case 0x30:
        return s->stats.mdio_writes;
    case 0x34:
        return s->stats.tx_packets;
    case 0x38:
        return s->stats.rx_packets;
    case 0x3c:
        return s->stats.no_buffer;
    case 0x40:
        return s->stats.rejected;
    case 0x44:
        return s->stats.tx_bytes;
    case 0x48:
        return s->stats.rx_bytes;
    case 0x4c:
        return REG(s, MAC_GLOBAL);
    case 0x50:
        return (s->tx << 16) | s->rx;
    case 0x54:
        return s->stats.gated;
    case 0x58:
        return s->stats.last_error;
    default:
        return 0;
    }
}

void s5l_fe_lab_init(S5LFeLab *s, Object *owner, MemoryRegion *ram,
                     hwaddr ram_base, const uint32_t *gate, qemu_irq irq,
                     bool lost_irq)
{
    s->irq = irq;
    s->gate = gate;
    s->lost_irq = lost_irq;
    s->ram = ram;
    s->ram_base = ram_base;
    s->ram_size = memory_region_size(ram);
    memory_region_init_io(&s->io, owner, &fe_ops, s, "s5l-fe-lab", 0x10000);
    memory_region_add_subregion(get_system_memory(), FE_BASE, &s->io);
}
