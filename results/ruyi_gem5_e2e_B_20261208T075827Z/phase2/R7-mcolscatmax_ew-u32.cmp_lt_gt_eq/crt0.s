# 1 "/home/dw/AME_gem5-ztt/example/common/crt0.S"
# 1 "<built-in>" 1
# 1 "<built-in>" 3
# 413 "<built-in>" 3
# 1 "<command line>" 1
# 1 "<built-in>" 2
# 1 "/home/dw/AME_gem5-ztt/example/common/crt0.S" 2
# 30 "/home/dw/AME_gem5-ztt/example/common/crt0.S"
    .section .text.init
    .globl _start
    .type _start, @function
_start:
    .option push
    .option norelax
    la gp, __global_pointer$
    .option pop
    la sp, __stack_top


    li t0, (1 << 13) | (1 << 9) | (1 << 23)
    csrs mstatus, t0

    la t0, __bss_start
    la t1, __bss_end
1:
    bgeu t0, t1, 2f
    sd zero, 0(t0)
    addi t0, t0, 8
    j 1b
2:
    call ztt_baremetal_start
3:
    wfi
    j 3b
    .size _start, . - _start
