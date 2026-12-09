.text
.globl ztt_generated
ztt_generated:
.globl ztt_target
ztt_target:
.4byte 0x0410012b # madd.ew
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
