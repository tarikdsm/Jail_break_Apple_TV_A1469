.syntax unified
.arm
.section .text.start, "ax"
.global _start
_start:
    cpsid if
    msr cpsr_c, #0xd3
    ldr sp, =0x9f020000
    mrc p15, 0, r0, c1, c0, 0
    bic r0, r0, #1
    bic r0, r0, #4
    bic r0, r0, #4096
    bic r0, r0, #2048
    mcr p15, 0, r0, c1, c0, 0
    dsb sy
    isb sy
    bl _stage1_main
1:
    wfi
    b 1b
