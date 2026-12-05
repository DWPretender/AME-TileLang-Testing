#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "phase1_operand_order_probe";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_order(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
#define ALL16(v) {v,v,v,v,v,v,v,v,v,v,v,v,v,v,v,v}
_Alignas(16) static uint32_t dst_in[16] = ALL16(100u);
_Alignas(16) static uint32_t values[16] = ALL16(200u);
_Alignas(16) static uint32_t indices[16] = ALL16(1u);
_Alignas(16) static uint32_t out_0[16];
int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) { fprintf(stderr, "FAIL acquire\n"); return 2; }
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_order(dst_in, values, indices, out_0);
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t st = 0;
    __asm__ volatile("csrr %0, 0x800" : "=r"(st) :: "memory");
    ame_test_release();
    fprintf(stderr, "AMESTATUS=0x%016llx\n", (unsigned long long)st);
    for (int r = 0; r < 4; ++r)
        fprintf(stderr, "OUT %08x %08x %08x %08x\n", out_0[4*r], out_0[4*r+1], out_0[4*r+2], out_0[4*r+3]);
    return 0;
}
