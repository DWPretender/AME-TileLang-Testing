.text
.globl ztt_generated
ztt_generated:
.4byte 0xa49002ab # ame.acquire
andi t0, t0, 1
beqz t0, 1f
li t1, 0x40000020
.4byte 0xa233002b # msettyp
la t2, input_0
li t0, 0
li t3, 16
2:
lw t1, 0(t2)
.4byte 0xb653002b # mmove32.m.x
addi t0, t0, 1
addi t2, t2, 4
blt t0, t3, 2b
la a0, buffer_0+16
li a1, 0x20
csrr t1, 0x800
la t2, ztt_initial_status
sw t1, 0(t2)
.globl ztt_target
ztt_target:
.4byte 0xacb5002b # mss.st
la t2, state_1
csrr t1, 0x800
sd t1, 0(t2)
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
.4byte 0x00000001, 0x00000002, 0x00000003, 0x00000004, 0x00000008, 0x00000007, 0x00000006, 0x00000005, 0x00000009, 0x0000000b, 0x0000000d, 0x0000000f, 0x00000010, 0x0000000e, 0x0000000c, 0x0000000a
.balign 16
.globl buffer_0
buffer_0:
.4byte 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7, 0x000003e7
.balign 16
.globl ztt_initial_status
ztt_initial_status:
.4byte 0x00000000
.balign 8
.globl state_1
state_1:
.8byte 0
