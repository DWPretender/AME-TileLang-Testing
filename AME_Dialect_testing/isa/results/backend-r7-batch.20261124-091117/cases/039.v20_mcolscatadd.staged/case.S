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
li t1, 0x20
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
csrr t1, 0x800
la t2, ztt_initial_status
sw t1, 0(t2)
.globl ztt_target
ztt_target:
addi sp, sp, -16
sd ra, 8(sp)
call test_mcolscatadd_ew
ld ra, 8(sp)
addi sp, sp, 16
la t2, state_1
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
.4byte 0x000000c8, 0x000000c9, 0x000000ca, 0x000000cb, 0x000000cc, 0x000000cd, 0x000000ce, 0x000000cf, 0x000000d0, 0x000000d1, 0x000000d2, 0x000000d3, 0x000000d4, 0x000000d5, 0x000000d6, 0x000000d7
.balign 16
.globl input_1
input_1:
.4byte 0x0000000a, 0x00000014, 0x0000001e, 0x00000028, 0x00000005, 0x00000006, 0x00000007, 0x00000008, 0x00000003, 0x00000001, 0x00000004, 0x00000001, 0x00000009, 0x00000009, 0x00000009, 0x00000009
.balign 16
.globl input_2
input_2:
.4byte 0x00000003, 0x00000003, 0x00000003, 0x00000003, 0x00000002, 0x00000001, 0x00000001, 0x00000000, 0x00000002, 0x00000002, 0x00000003, 0x00000003, 0x00000001, 0x00000000, 0x00000000, 0x00000000
.balign 16
.globl ztt_initial_status
ztt_initial_status:
.4byte 0x00000000
.balign 8
.globl state_1
state_1:
.8byte 0
.balign 16
.globl output_0
output_0:
.4byte 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000, 0x00000000
