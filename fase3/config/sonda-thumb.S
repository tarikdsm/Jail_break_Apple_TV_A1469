/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Sonda volátil Thumb: devolve R0 XOR 0xa1469003 sem tocar em periféricos. */
.syntax unified
.thumb
.global _start
_start:
    movw r1, #0x9003
    movt r1, #0xa146
    eor r0, r0, r1
    bx lr
