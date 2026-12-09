.text
.globl ztt_generated
ztt_generated:
li a1, 0x0
.globl ztt_target
ztt_target:
.4byte 0xa495852b # ame.acquire
la t2, state_0
sd a0, 0(t2)
la t2, state_1
csrr t1, 0xcc3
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
.balign 8
.globl state_0
state_0:
.8byte 0
.balign 8
.globl state_1
state_1:
.8byte 0
