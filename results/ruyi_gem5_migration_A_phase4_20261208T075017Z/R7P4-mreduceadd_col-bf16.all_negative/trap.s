# 1 "/home/dw/AME_Dialect_testing/isa/trap.S"
# 1 "<built-in>" 1
# 1 "<built-in>" 3
# 430 "<built-in>" 3
# 1 "<command line>" 1
# 1 "<built-in>" 2
# 1 "/home/dw/AME_Dialect_testing/isa/trap.S" 2

    .text
    .p2align 2
    .globl ztt_trap_entry
    .type ztt_trap_entry, @function
ztt_trap_entry:
    csrr a0, mcause
    csrr a1, mepc
    csrr a2, mtval
    tail ztt_report_trap
    .size ztt_trap_entry, . - ztt_trap_entry
