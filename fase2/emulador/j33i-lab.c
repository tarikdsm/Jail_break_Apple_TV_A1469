/* SPDX-License-Identifier: GPL-2.0-or-later */
/*
 * j33i-lab: small, synthetic, uniprocessor Linux driver test machine.
 *
 * Intended for QEMU 8.2.2, hw/arm, with PL011 and PL310 selected.
 * Register semantics follow the Linux irq-apple-aic1, clk-s5l8940x-pmgr,
 * mach-apple/s5l8947x and mach-apple/wdt-clocksource drivers. No Apple
 * firmware, storage, host device or board-specific boot path is involved.
 * The PL011 and the lab-only syscon are test instruments. Timing, gate
 * transitions and arbitration are synthetic. No SMP or live migration.
 */

#include "qemu/osdep.h"
#include "qapi/error.h"
#include "qemu/error-report.h"
#include "qemu/host-utils.h"
#include "qemu/timer.h"
#include "qemu/units.h"
#include "cpu.h"
#include "exec/address-spaces.h"
#include "hw/arm/boot.h"
#include "hw/boards.h"
#include "hw/char/pl011.h"
#include "hw/irq.h"
#include "hw/sysbus.h"
#include "sysemu/reset.h"
#include "sysemu/runstate.h"
#include "sysemu/sysemu.h"
#include "s5l-fe-lab.h"

#define TYPE_J33I_LAB MACHINE_TYPE_NAME("j33i-lab")
OBJECT_DECLARE_SIMPLE_TYPE(J33iLabState, J33I_LAB)

#define LAB_BASE        0x10000000
#define PL011_BASE      0x32500000
#define PL011_IRQ       21
#define FE_IRQ          27
#define FE_GATE         79
#define L2X0_BASE       0x3e000000
#define PMGR_BASE       0x3f100000
#define AIC_BASE        0x3f200000
#define RAM_BASE        0x80000000
#define NR_IRQS         192
#define IRQ_WORDS       (NR_IRQS / 32)
#define LOCAL_TIMER     (1u << 1)
#define EVENT_TIMER     ((7u << 16) | 1)
#define EVENT_HW        (1u << 16)

#define AIC_INFO        0x0004
#define AIC_CONFIG      0x0010
#define AIC_TIME_LO     0x0020
#define AIC_TIME_HI     0x0028
#define AIC_WHOAMI      0x2000
#define AIC_EVENT       0x2004
#define AIC_TMR_CFG     0x2010
#define AIC_TMR_CNT     0x2014
#define AIC_TMR_STAT    0x2018
#define AIC_LOCAL_SET   0x201c
#define AIC_LOCAL_CLR   0x2020
#define AIC_TARGET      0x3000
#define AIC_SW_SET      0x4000
#define AIC_SW_CLR      0x4080
#define AIC_MASK_SET    0x4100
#define AIC_MASK_CLR    0x4180
#define AIC_HW_STATE    0x4200
#define AIC_CPU0        0x5000

#define PMGR_PLL1       0x0008
#define PMGR_DOUBLER    0x0038
#define PMGR_PERF_WORD  0x0220
#define PMGR_PERF_CTL   0x0300
#define PMGR_GATE       0x1008
#define NR_GATES        128
#define WDT_CURRENT     0x3020
#define WDT_BITE        0x3024
#define WDT_BARK        0x3028
#define WDT_CTRL        0x302c
#define WDT_RESET_EN    (1u << 2)

typedef struct J33iRegs {
    uint32_t config, local_mask, timer_cfg, timer_cnt, timer_stat;
    int64_t timer_end_ns;
    uint32_t level[IRQ_WORDS], sw[IRQ_WORDS];
    uint32_t mask[IRQ_WORDS], target[IRQ_WORDS];
    uint32_t gates[NR_GATES], perf[4], doubler, perf_ctl;
    uint32_t wdt_start, wdt_bite, wdt_bark, wdt_ctrl;
    uint64_t wdt_origin, wdt_old_sum, wdt_new_sum;
    uint32_t wdt_writes, wdt_wraps;
    uint32_t timer_acks, hw_acks, uart_acks, gate_changes, fe_acks;
} J33iRegs;

struct J33iLabState {
    MachineState parent_obj;
    struct arm_boot_info bootinfo;
    MemoryRegion aic, pmgr, lab;
    qemu_irq cpu_irq;
    QEMUTimer *countdown, *watchdog;
    J33iRegs regs;
    bool fe_loopback, fe_lost_irq;
    S5LFeLab fe;
};

/* 24 MHz = 3 cycles per 125 ns. Round all programmed delays up. */
static uint64_t ticks_now(void)
{
    uint64_t ns = qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL);

    return ns / 125 * 3 + ns % 125 * 3 / 125;
}

static int64_t deadline_ns(uint32_t ticks)
{
    return qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL) +
           ((uint64_t)ticks * 125 + 2) / 3;
}

static uint32_t pending_event(const J33iRegs *r)
{
    unsigned i;

    if (!(r->config & 1)) {
        return 0;
    }
    if ((r->timer_cfg & 1) && r->timer_stat && !(r->local_mask & LOCAL_TIMER)) {
        return EVENT_TIMER;
    }
    for (i = 0; i < IRQ_WORDS; i++) {
        uint32_t bits = (r->level[i] | r->sw[i]) & r->target[i] & ~r->mask[i];

        if (bits) {
            return EVENT_HW | (i * 32 + ctz32(bits));
        }
    }
    return 0;
}

static void drive_irq(J33iLabState *s)
{
    qemu_set_irq(s->cpu_irq, pending_event(&s->regs) != 0);
}

static void external_irq(void *opaque, int line, int level)
{
    J33iLabState *s = opaque;
    uint32_t bit = 1u << (line % 32);

    if (level) {
        s->regs.level[line / 32] |= bit;
    } else {
        s->regs.level[line / 32] &= ~bit;
    }
    drive_irq(s);
}

static uint32_t acknowledge_event(J33iLabState *s)
{
    J33iRegs *r = &s->regs;
    uint32_t event = pending_event(r);

    /* Auto-mask on acknowledge. Level IRQs stay asserted until serviced. */
    if (event == EVENT_TIMER) {
        r->timer_acks++;
        r->local_mask |= LOCAL_TIMER;
    } else if (event) {
        unsigned n = event & 0xffff;

        r->hw_acks++;
        r->uart_acks += n == PL011_IRQ;
        r->fe_acks += n == FE_IRQ;
        r->mask[n / 32] |= 1u << (n % 32);
    }
    drive_irq(s);
    return event;
}

static void countdown_expired(void *opaque)
{
    J33iLabState *s = opaque;

    s->regs.timer_cnt = 0;
    s->regs.timer_stat = 1;
    drive_irq(s);
}

static uint32_t countdown_left(const J33iRegs *r)
{
    int64_t ns;

    if (!(r->timer_cfg & 1)) {
        return r->timer_cnt;
    }
    ns = r->timer_end_ns - qemu_clock_get_ns(QEMU_CLOCK_VIRTUAL);
    return ns > 0 ? (ns * 3 + 124) / 125 : 0;
}

static void program_countdown(J33iLabState *s)
{
    J33iRegs *r = &s->regs;

    if (r->timer_cfg & 1) {
        r->timer_end_ns = deadline_ns(r->timer_cnt);
        timer_mod(s->countdown, r->timer_end_ns);
    } else {
        timer_del(s->countdown);
    }
}

static hwaddr cpu0_alias(hwaddr off)
{
    return off >= AIC_CPU0 && off < AIC_CPU0 + 0x80 ?
           off - AIC_CPU0 + AIC_WHOAMI : off;
}

static uint64_t aic_read(void *opaque, hwaddr off, unsigned size)
{
    J33iLabState *s = opaque;
    J33iRegs *r = &s->regs;
    unsigned n, word = (off & 0x7f) / 4;

    switch (cpu0_alias(off)) {
    case AIC_INFO:
        return NR_IRQS;
    case AIC_CONFIG:
        return r->config;
    case AIC_TIME_LO:
        return (uint32_t)ticks_now();
    case AIC_TIME_HI:
        return ticks_now() >> 32;
    case AIC_WHOAMI:
        return 0;
    case AIC_EVENT:
        return acknowledge_event(s);
    case AIC_TMR_CFG:
        return r->timer_cfg;
    case AIC_TMR_CNT:
        return countdown_left(r);
    case AIC_TMR_STAT:
        return r->timer_stat;
    case AIC_LOCAL_SET:
    case AIC_LOCAL_CLR:
        return r->local_mask;
    case AIC_TARGET ... AIC_TARGET + NR_IRQS * 4 - 1:
        n = (off - AIC_TARGET) / 4;
        return (r->target[n / 32] >> (n % 32)) & 1;
    case AIC_SW_SET ... AIC_SW_SET + IRQ_WORDS * 4 - 1:
    case AIC_SW_CLR ... AIC_SW_CLR + IRQ_WORDS * 4 - 1:
        return r->sw[word];
    case AIC_MASK_SET ... AIC_MASK_SET + IRQ_WORDS * 4 - 1:
    case AIC_MASK_CLR ... AIC_MASK_CLR + IRQ_WORDS * 4 - 1:
        return r->mask[word];
    case AIC_HW_STATE ... AIC_HW_STATE + IRQ_WORDS * 4 - 1:
        return r->level[word];
    default:
        return 0;
    }
}

static void aic_write(void *opaque, hwaddr off, uint64_t val, unsigned size)
{
    J33iLabState *s = opaque;
    J33iRegs *r = &s->regs;
    unsigned n, word = (off & 0x7f) / 4;

    switch (cpu0_alias(off)) {
    case AIC_CONFIG:
        r->config = val;
        break;
    case AIC_TMR_CFG:
        r->timer_cnt = countdown_left(r);
        r->timer_cfg = val;
        program_countdown(s);
        break;
    case AIC_TMR_CNT:
        r->timer_cnt = val;
        program_countdown(s);
        break;
    case AIC_TMR_STAT:
        r->timer_stat &= ~val;
        break;
    case AIC_LOCAL_SET:
        r->local_mask |= val;
        break;
    case AIC_LOCAL_CLR:
        r->local_mask &= ~val;
        break;
    case AIC_TARGET ... AIC_TARGET + NR_IRQS * 4 - 1:
        n = (off - AIC_TARGET) / 4;
        r->target[n / 32] &= ~(1u << (n % 32));
        r->target[n / 32] |= (val & 1) << (n % 32);
        break;
    case AIC_SW_SET ... AIC_SW_SET + IRQ_WORDS * 4 - 1:
        r->sw[word] |= val;
        break;
    case AIC_SW_CLR ... AIC_SW_CLR + IRQ_WORDS * 4 - 1:
        r->sw[word] &= ~val;
        break;
    case AIC_MASK_SET ... AIC_MASK_SET + IRQ_WORDS * 4 - 1:
        r->mask[word] |= val;
        break;
    case AIC_MASK_CLR ... AIC_MASK_CLR + IRQ_WORDS * 4 - 1:
        r->mask[word] &= ~val;
        break;
    default:
        return; /* No IPIs on the single-CPU test machine. */
    }
    drive_irq(s);
}

/* Keep natural modulo-2^32 wraps separate from guest-initiated rebases. */
static uint64_t wdt_full(const J33iRegs *r, uint64_t now)
{
    return now - r->wdt_origin + r->wdt_start;
}

static uint32_t wdt_ticks(const J33iRegs *r)
{
    return wdt_full(r, ticks_now());
}

static void wdt_rebase(J33iRegs *r, uint32_t value)
{
    uint64_t now = ticks_now();
    uint64_t old = wdt_full(r, now);

    r->wdt_writes++;
    r->wdt_wraps += old >> 32;
    r->wdt_old_sum += (uint32_t)old;
    r->wdt_new_sum += value;
    r->wdt_origin = now;
    r->wdt_start = value;
}

static void watchdog_expired(void *opaque)
{
    J33iLabState *s = opaque;

    s->regs.wdt_ctrl = 0;
    qemu_system_reset_request(SHUTDOWN_CAUSE_GUEST_RESET);
}

static void program_watchdog(J33iLabState *s)
{
    J33iRegs *r = &s->regs;

    if (r->wdt_ctrl & WDT_RESET_EN) {
        uint32_t now = wdt_ticks(r);
        uint32_t left = now < r->wdt_bite ? r->wdt_bite - now : 0;

        timer_mod(s->watchdog, deadline_ns(left));
    } else {
        timer_del(s->watchdog);
    }
}

static uint64_t pmgr_read(void *opaque, hwaddr off, unsigned size)
{
    J33iLabState *s = opaque;
    J33iRegs *r = &s->regs;

    switch (off) {
    case PMGR_PLL1:
        return 0xa0000000; /* Pretend the PLL is locked. */
    case PMGR_DOUBLER:
        return r->doubler;
    case PMGR_PERF_WORD ... PMGR_PERF_WORD + 15:
        return r->perf[(off - PMGR_PERF_WORD) / 4];
    case PMGR_PERF_CTL:
        return r->perf_ctl;
    case PMGR_GATE ... PMGR_GATE + NR_GATES * 4 - 1:
        return r->gates[(off - PMGR_GATE) / 4];
    case WDT_CURRENT:
        return wdt_ticks(r);
    case WDT_BITE:
        return r->wdt_bite;
    case WDT_BARK:
        return r->wdt_bark;
    case WDT_CTRL:
        return r->wdt_ctrl;
    default:
        return 0;
    }
}

static void pmgr_write(void *opaque, hwaddr off, uint64_t val, unsigned size)
{
    J33iLabState *s = opaque;
    J33iRegs *r = &s->regs;
    unsigned gate;

    switch (off) {
    case PMGR_DOUBLER:
        r->doubler = val & ~(1u << 30);
        return;
    case PMGR_PERF_WORD ... PMGR_PERF_WORD + 15:
        r->perf[(off - PMGR_PERF_WORD) / 4] = val;
        return;
    case PMGR_PERF_CTL:
        r->perf_ctl = val & ~0x00ff0000u;
        return;
    case PMGR_GATE ... PMGR_GATE + NR_GATES * 4 - 1:
        gate = (off - PMGR_GATE) / 4;
        if ((val ^ r->gates[gate]) & 15) {
            r->gate_changes++;
        }
        r->gates[gate] = (val & ~0xf0u) | ((val & 15) << 4);
        return;
    case WDT_CURRENT:
        wdt_rebase(r, val);
        break;
    case WDT_BITE:
        r->wdt_bite = val;
        break;
    case WDT_BARK:
        r->wdt_bark = val; /* The second comparator has no action here. */
        return;
    case WDT_CTRL:
        r->wdt_ctrl = val & WDT_RESET_EN;
        break;
    default:
        return;
    }
    program_watchdog(s);
}

/* Observation is deliberately side-effect free, unlike reading AIC_EVENT. */
static uint64_t lab_read(void *opaque, hwaddr off, unsigned size)
{
    J33iLabState *s = opaque;
    J33iRegs *r = &s->regs;

    switch (off) {
    case 0x10:
        return r->timer_acks;
    case 0x14:
        return r->hw_acks;
    case 0x18:
        return wdt_ticks(r);
    case 0x1c:
        return r->gate_changes;
    case 0x20:
        return r->uart_acks;
    case 0x24:
        return pending_event(r);
    case 0x28 ... 0x58:
        return s->fe_loopback ? s5l_fe_lab_stat(&s->fe, off) : 0;
    case 0x5c:
        return s->fe_loopback ? r->fe_acks : 0;
    case 0x60:
        return r->wdt_writes;
    case 0x64:
        return (uint32_t)r->wdt_old_sum;
    case 0x68:
        return r->wdt_old_sum >> 32;
    case 0x6c:
        return wdt_ticks(r);
    case 0x70:
        return s->fe_loopback ? s->fe.stats.irq_skipped : 0;
    case 0x74:
        return (uint32_t)r->wdt_new_sum;
    case 0x78:
        return r->wdt_new_sum >> 32;
    case 0x7c:
        return r->wdt_wraps + (wdt_full(r, ticks_now()) >> 32);
    default:
        return 0;
    }
}

static void lab_write(void *opaque, hwaddr off, uint64_t val, unsigned size)
{
    if (off == 0 && (val & 1)) {
        qemu_system_shutdown_request(SHUTDOWN_CAUSE_GUEST_SHUTDOWN);
    }
}

static const MemoryRegionOps aic_ops = {
    .read = aic_read,
    .write = aic_write,
    .endianness = DEVICE_LITTLE_ENDIAN,
    .valid = { .min_access_size = 4, .max_access_size = 4 },
};

static const MemoryRegionOps pmgr_ops = {
    .read = pmgr_read,
    .write = pmgr_write,
    .endianness = DEVICE_LITTLE_ENDIAN,
    .valid = { .min_access_size = 4, .max_access_size = 4 },
};

static const MemoryRegionOps lab_ops = {
    .read = lab_read,
    .write = lab_write,
    .endianness = DEVICE_LITTLE_ENDIAN,
    .valid = { .min_access_size = 4, .max_access_size = 4 },
};

static void j33i_reset(void *opaque)
{
    J33iLabState *s = opaque;
    J33iRegs *r = &s->regs;

    timer_del(s->countdown);
    timer_del(s->watchdog);
    memset(r, 0, sizeof(*r));
    memset(r->mask, 0xff, sizeof(r->mask));
    r->local_mask = UINT32_MAX;
    r->timer_cfg = 0xe;
    r->wdt_origin = ticks_now();
    if (s->fe_loopback) {
        s5l_fe_lab_reset(&s->fe);
    }
    drive_irq(s);
}

static void j33i_init(MachineState *ms)
{
    J33iLabState *s = J33I_LAB(ms);
    MemoryRegion *sysmem = get_system_memory();
    Object *cpuobj;

    if (ms->ram_size > 512 * MiB) {
        error_report("j33i-lab supports at most 512 MiB of RAM");
        exit(1);
    }
    if (s->fe_lost_irq && !s->fe_loopback) {
        error_report("j33i-lab: fe-lost-irq=on requires fe-loopback=on");
        exit(1);
    }
    cpuobj = object_new(ms->cpu_type);
    object_property_set_bool(cpuobj, "has_el3", false, &error_fatal);
    qdev_realize(DEVICE(cpuobj), NULL, &error_fatal);
    s->cpu_irq = qdev_get_gpio_in(DEVICE(cpuobj), ARM_CPU_IRQ);
    s->countdown = timer_new_ns(QEMU_CLOCK_VIRTUAL, countdown_expired, s);
    s->watchdog = timer_new_ns(QEMU_CLOCK_VIRTUAL, watchdog_expired, s);
    qemu_register_reset(j33i_reset, s);

    memory_region_add_subregion(sysmem, RAM_BASE, ms->ram);
    memory_region_init_io(&s->aic, OBJECT(ms), &aic_ops, s,
                          "j33i-lab.aic", 0x10000);
    memory_region_add_subregion(sysmem, AIC_BASE, &s->aic);
    memory_region_init_io(&s->pmgr, OBJECT(ms), &pmgr_ops, s,
                          "j33i-lab.pmgr", 0x7000);
    memory_region_add_subregion(sysmem, PMGR_BASE, &s->pmgr);
    memory_region_init_io(&s->lab, OBJECT(ms), &lab_ops, s,
                          "j33i-lab.syscon", 0x1000);
    memory_region_add_subregion(sysmem, LAB_BASE, &s->lab);

    sysbus_create_simple("l2x0", L2X0_BASE, NULL);
    pl011_create(PL011_BASE, qemu_allocate_irq(external_irq, s, PL011_IRQ),
                 serial_hd(0));
    if (s->fe_loopback) {
        s5l_fe_lab_init(&s->fe, OBJECT(ms), ms->ram, RAM_BASE,
                        &s->regs.gates[FE_GATE],
                        qemu_allocate_irq(external_irq, s, FE_IRQ),
                        s->fe_lost_irq);
    }
    s->bootinfo.board_id = -1;
    s->bootinfo.loader_start = RAM_BASE;
    s->bootinfo.ram_size = ms->ram_size;
    arm_load_kernel(ARM_CPU(cpuobj), ms, &s->bootinfo);
}

static bool j33i_get_fe(Object *obj, Error **errp)
{
    return J33I_LAB(obj)->fe_loopback;
}

static void j33i_set_fe(Object *obj, bool value, Error **errp)
{
    J33iLabState *s = J33I_LAB(obj);

    if (s->cpu_irq) {
        error_setg(errp, "fe-loopback can only be set at machine creation");
        return;
    }
    s->fe_loopback = value;
}

static bool j33i_get_lost_irq(Object *obj, Error **errp)
{
    return J33I_LAB(obj)->fe_lost_irq;
}

static void j33i_set_lost_irq(Object *obj, bool value, Error **errp)
{
    J33iLabState *s = J33I_LAB(obj);

    if (s->cpu_irq) {
        error_setg(errp, "fe-lost-irq can only be set at machine creation");
        return;
    }
    s->fe_lost_irq = value;
}

static void j33i_class_init(ObjectClass *oc, void *data)
{
    MachineClass *mc = MACHINE_CLASS(oc);
    static const char * const valid_cpus[] = {
        ARM_CPU_TYPE_NAME("cortex-a9"), NULL,
    };

    mc->desc = "J33i Linux driver laboratory (synthetic Cortex-A9 board)";
    mc->init = j33i_init;
    mc->valid_cpu_types = valid_cpus;
    mc->default_cpu_type = valid_cpus[0];
    mc->max_cpus = 1;
    mc->default_ram_size = 512 * MiB;
    mc->default_ram_id = "j33i-lab.ram";
    mc->no_parallel = true;
    mc->no_floppy = true;
    mc->no_cdrom = true;
    mc->no_sdcard = true;
    object_class_property_add_bool(oc, "fe-loopback", j33i_get_fe, j33i_set_fe);
    object_class_property_set_description(oc, "fe-loopback",
        "Private S5L Ethernet loopback for driver tests (default off)");
    object_class_property_add_bool(oc, "fe-lost-irq", j33i_get_lost_irq,
                                   j33i_set_lost_irq);
    object_class_property_set_description(oc, "fe-lost-irq",
        "Suppress the first 127 Ethernet completions per machine reset "
        "(requires fe-loopback, default off)");
}

static const TypeInfo j33i_type = {
    .name = TYPE_J33I_LAB,
    .parent = TYPE_MACHINE,
    .instance_size = sizeof(J33iLabState),
    .class_init = j33i_class_init,
};

static void j33i_register_types(void)
{
    type_register_static(&j33i_type);
}

type_init(j33i_register_types)
