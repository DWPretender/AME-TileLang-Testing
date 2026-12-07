#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_boundary_first_element.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U, 0x170ce8a3U};
_Alignas(16) static const uint32_t in_values[16] = {0x7fffffffU, 0x000000e3U, 0x000000e3U, 0x000000e3U, 0x7fffffffU, 0x000000e3U, 0x000000e3U, 0x000000e3U, 0x7fffffffU, 0x000000e3U, 0x000000e3U, 0x000000e3U, 0x7fffffffU, 0x000000e3U, 0x000000e3U, 0x000000e3U};
_Alignas(16) static const uint32_t in_indices[16] = {0xa15cc5b9U, 0x38a5aa35U, 0x4b5c23edU, 0x6a684cfbU, 0xe5fd5a53U, 0x9036cd41U, 0x91cf8914U, 0x46bbad4fU, 0x0af835aaU, 0x76e16743U, 0xef0e7de3U, 0xc5adb716U, 0x34681a9bU, 0xc4412308U, 0x0c73ea48U, 0x619650c6U};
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
    probe_mcolscatmax_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
