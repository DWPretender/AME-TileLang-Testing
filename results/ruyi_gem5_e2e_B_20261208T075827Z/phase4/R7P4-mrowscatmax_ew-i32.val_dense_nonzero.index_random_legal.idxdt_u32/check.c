#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_dense_nonzero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U, 0x5d1f2939U};
_Alignas(16) static const uint32_t in_values[16] = {0x3ee0d81aU, 0x955f9446U, 0xd85da417U, 0xe6ba69e0U, 0x4b84b37fU, 0xb5c72f77U, 0xdfc3374eU, 0xf6ff4489U, 0xc4656265U, 0x786a1e18U, 0x030768c4U, 0xf8305418U, 0x51611fbeU, 0x126dbae2U, 0xa30a8cf7U, 0x1d6a6c0aU};
_Alignas(16) static const uint32_t in_indices[16] = {0x235dc8d3U, 0x7482043bU, 0xde885e23U, 0x95b679c5U, 0xc19bb2e7U, 0xd2a50e14U, 0xe422d0cdU, 0x5de36636U, 0xd90ace60U, 0xf4ac4b89U, 0xda18cb0dU, 0x34da2f6bU, 0x2843a7e4U, 0x8c421be9U, 0x07ed27b5U, 0x2bb8dd97U};
_Alignas(16) static uint32_t out0[16] = {0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU};
int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
        return 2;
    }
    fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_mrowscatmax_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t st = 0;
    __asm__ volatile("csrr %0, 0x800" : "=r"(st) :: "memory");
    ame_test_release();
    uint64_t own_after = 0;
    __asm__ volatile("csrr %0, 0xcc3" : "=r"(own_after) :: "memory");
    fprintf(stderr, "AMESTATUS=0x%016llx\n", (unsigned long long)st);
    fprintf(stderr, "AMEOWN_AFTER=0x%016llx\n", (unsigned long long)own_after);
    fprintf(stderr, "RELEASE_DONE\n");
    fprintf(stderr, "OUT0=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", out0[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_DST=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_dst[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_VALUES=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_values[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_INDICES=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_indices[i]);
    fprintf(stderr, "\n");
    return 0;
}
