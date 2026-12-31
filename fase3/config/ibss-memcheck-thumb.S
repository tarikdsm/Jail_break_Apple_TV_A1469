.syntax unified
.thumb
.section .text
.balign 4
.global ibss_memcheck
.type ibss_memcheck, %function

ibss_memcheck:
    push {r4, r5, lr}
    ldr r4, memmove
    ldr r0, loadaddr
    ldr r1, imageaddr
    ldr r2, imagesize
    blx r4
    ldr r0, loadaddr
    ldr r1, imageaddr
    ldr r2, imagesize
.Lcompare:
    ldrb r3, [r0]
    ldrb r5, [r1]
    adds r0, #1
    adds r1, #1
    cmp r3, r5
    bne.n .Lmismatch
    subs r2, #1
    bne.n .Lcompare
    movs r0, #0
    pop {r4, r5, pc}
.Lmismatch:
    movs r0, #1
    pop {r4, r5, pc}

.org 92
loadaddr:
    .word 0xdead0001
imageaddr:
    .word 0xdead0002
imagesize:
    .word 0xdead0003
memmove:
    .word 0xdead0004
.size ibss_memcheck, . - ibss_memcheck
