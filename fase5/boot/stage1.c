#include "stage1-core.h"
#include "stage1-config.h"
#define BOOT_SPLASH 0
#include "hdmi-boot.h"

#define STAGE1_SCAN_START 0x80000000U
#define STAGE1_SCAN_END   0x9f7aa000U
#define STAGE1_DEST       0x9f800000U
#define STAGE1_WDT        0x3f103020U
#define STAGE1_UART1      0x32600000U
#define STAGE1_UART1_GATE 0x3f10116cU

static const uint8_t stage1_mcu_entry[] = {0x53, 0x74, 0x04, 0x01, 0x00, 0x01, 0x03, 0x7c, 0x06};
static const uint8_t stage1_mcu_error[] = {0x53, 0x74, 0x04, 0x03, 0x00, 0x01, 0x02, 0x81, 0x4f};
static const uint8_t stage1_mcu_jump[] = {0x53, 0x74, 0x04, 0x05, 0x00, 0x01, 0x01, 0x96, 0xb5};

static void arm_watchdog(void) {
    volatile uint32_t *wdt = (volatile uint32_t *)STAGE1_WDT;
    wdt[3] = 0;
    __asm__ volatile("dsb sy" ::: "memory");
    wdt[0] = 0;
    wdt[1] = 120U * 24000000U;
    wdt[3] = 4;
    __asm__ volatile("dsb sy" ::: "memory");
}

static void stage1_mcu_init(void) {
    volatile uint32_t *gate = (volatile uint32_t *)STAGE1_UART1_GATE;
    volatile uint32_t *uart = (volatile uint32_t *)STAGE1_UART1;
    *gate = (*gate & ~0x10fU) | 0xfU;
    for (uint32_t i = 0; i < 200000; i++) {
        uint32_t value = *gate;
        if (!((value ^ (value >> 4)) & 0xfU)) break;
    }
    uart[0x00 / 4] = 3;
    uart[0x04 / 4] = 5;
    uart[0x08 / 4] = 0;
    uart[0x0c / 4] = 0;
    uart[0x28 / 4] = 5;
    uart[0x2c / 4] = 0;
    __asm__ volatile("dsb sy" ::: "memory");
}

static void stage1_mcu_send(const uint8_t *frame) {
    volatile uint32_t *uart = (volatile uint32_t *)STAGE1_UART1;
    for (uint32_t i = 0; i < 9; i++) {
        uint32_t timeout = 100000;
        while (!(((volatile uint8_t *)uart)[0x10] & 4U) && --timeout) {}
        if (!timeout) return;
        ((volatile uint8_t *)uart)[0x20] = frame[i];
    }
}

static void stage1_color(uint32_t argb) {
    volatile uint32_t *fb = (volatile uint32_t *)S5L_FB_PHYS;
    for (uint32_t i = 0; i < (S5L_STRIDE * S5L_FB_H) / 4; i++) fb[i] = argb;
    __asm__ volatile("dsb sy" ::: "memory");
}

void stage1_main(void) {
    arm_watchdog();
    stage1_mcu_init();
    stage1_mcu_send(stage1_mcu_entry);
    hdmi_boot_init();
    stage1_color(0xff0000ffU);
    int result = stage1_reconstruct(
        (const uint8_t *)STAGE1_SCAN_START,
        STAGE1_SCAN_END - STAGE1_SCAN_START,
        (uint8_t *)STAGE1_DEST, &stage1_generated_config);
    if (result == 0) {
        stage1_mcu_send(stage1_mcu_jump);
        stage1_color(0xff00ff00U);
        __asm__ volatile("dsb sy; isb sy" ::: "memory");
        ((void (*)(void))STAGE1_DEST)();
    }
    stage1_mcu_send(stage1_mcu_error);
    stage1_color(0xffff0000U);
    for (;;) __asm__ volatile("wfi");
}
