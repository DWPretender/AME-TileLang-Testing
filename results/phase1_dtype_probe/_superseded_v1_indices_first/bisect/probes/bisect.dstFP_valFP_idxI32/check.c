#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "phase1_bisect_probe";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_bisect(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_d[16] = {0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U,0x3f800000U};
_Alignas(16) static uint32_t in_v[16] = {0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U,0x40000000U};
_Alignas(16) static uint32_t in_i[16] = {1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1};
_Alignas(16) static uint32_t out_0[16];
int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) { fprintf(stderr, "FAIL acquire\n"); return 2; }
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_bisect(in_d, in_v, in_i, out_0);
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t st = 0;
    __asm__ volatile("csrr %0, 0x800" : "=r"(st) :: "memory");
    ame_test_release();
    fprintf(stderr, "AMESTATUS=0x%016llx OUT0=0x%08x\n", (unsigned long long)st, out_0[0]);
    return 0;
}
