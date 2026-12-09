.text
.globl ztt_generated
ztt_generated:
.4byte 0xa49002ab # ame.acquire
andi t0, t0, 1
beqz t0, 1f
li t1, 0x40000020
.4byte 0xa233002b # msettyp
li t1, 0x40000020
.4byte 0xa23300ab # msettyp
li t1, 0x40000020
.4byte 0xa233012b # msettyp
la t2, input_0
li t0, 0
li t3, 16
2:
lw t1, 0(t2)
.4byte 0xb653002b # mmove32.m.x
addi t0, t0, 1
addi t2, t2, 4
blt t0, t3, 2b
la t2, input_1
li t0, 0
li t3, 16
2:
lw t1, 0(t2)
.4byte 0xb65300ab # mmove32.m.x
addi t0, t0, 1
addi t2, t2, 4
blt t0, t3, 2b
la t2, input_2
li t0, 0
li t3, 16
2:
lw t1, 0(t2)
.4byte 0xb653012b # mmove32.m.x
addi t0, t0, 1
addi t2, t2, 4
blt t0, t3, 2b
li a0, 0x0
li a1, 0x1
.4byte 0x6e15012b # mrowshift.ew.x
csrr t1, 0x800
la t2, ztt_initial_status
sw t1, 0(t2)
.globl ztt_target
ztt_target:
addi sp, sp, -16
sd ra, 8(sp)
call test_mrowshift_ew_x
ld ra, 8(sp)
addi sp, sp, 16
la t2, state_2
csrr t1, 0x800
sd t1, 0(t2)
la t2, output_0
li t0, 0
li t3, 16
2:
.4byte 0xbe50032b # mmove32.x.m
sw t1, 0(t2)
addi t0, t0, 1
addi t2, t2, 4
blt t0, t3, 2b
la t2, output_1
li t0, 0
li t3, 16
2:
.4byte 0xbe51032b # mmove32.x.m
sw t1, 0(t2)
addi t0, t0, 1
addi t2, t2, 4
blt t0, t3, 2b
csrr t0, 0xcc3
andi t0, t0, 1
beqz t0, 3f
.4byte 0xa4a0002b # ame.release
3:
li a0, 0
ret
1:
li a0, 2
ret
.data
.balign 16
.globl input_0
input_0:
.4byte 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7
.balign 16
.globl input_1
input_1:
.4byte 0x0000000b, 0x00000016, 0x00000021, 0x0000002c, 0x00000037, 0x00000042, 0x0000004d, 0x00000058, 0x00000063, 0x0000006f, 0x0000007a, 0x00000085, 0x00000090, 0x0000009b, 0x000000a6, 0x000000b1
.balign 16
.globl input_2
input_2:
.4byte 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378, 0x00000378
.balign 16
.globl ztt_initial_status
ztt_initial_status:
.4byte 0x00000000
.balign 8
.globl state_2
state_2:
.8byte 0
.balign 16
.globl output_0
output_0:
.4byte 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000
.balign 16
.globl output_1
output_1:
.4byte 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000
