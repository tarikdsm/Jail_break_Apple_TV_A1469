.syntax unified
.thumb
.section .text
.balign 4
.global plataforma_trampoline
.type plataforma_trampoline, %function

plataforma_trampoline:
    push {r4, lr}
    ldr r4, target
    blx r4
    pop {r4, pc}
.balign 4
target:
    .word 0x00006c75
    .hword 0
.balign 1
.size plataforma_trampoline, . - plataforma_trampoline
