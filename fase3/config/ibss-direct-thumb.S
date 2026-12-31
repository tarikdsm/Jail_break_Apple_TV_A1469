.syntax unified
.thumb
.section .text
.balign 4
.global ibss_direct
.type ibss_direct, %function

.macro MARK value
    movw r1, #0x2100
    movt r1, #0x3401
    movs r2, #\value
    str r2, [r1]
.endm

ibss_direct:
    MARK 1
    ldr r4, memmove
    ldr r0, loadaddr
    ldr r1, imageaddr
    ldr r2, imagesize
    blx r4
    MARK 2
    ldr r4, platform_get_boot_trampoline
    blx r4
    mov r5, r0
    movs r0, #0
    ldr r4, platform_bootprep
    blx r4
    ldr r4, usb_quiesce_no_free
    blx r4
    ldr r4, arch_cpu_quiesce
    blx r4
    dsb sy
    isb sy
    cpsid if
    mov r0, r5
    MARK 5
    blx r5

.org 92
loadaddr:
    .word 0xdead0001
imageaddr:
    .word 0xdead0002
imagesize:
    .word 0xdead0003
memmove:
    .word 0xdead0004
platform_get_boot_trampoline:
    .word 0xdead0005
platform_bootprep:
    .word 0xdead0006
usb_quiesce_no_free:
    .word 0xdead0007

.org 136
arch_cpu_quiesce:
    .word 0xdead000c
.size ibss_direct, . - ibss_direct
