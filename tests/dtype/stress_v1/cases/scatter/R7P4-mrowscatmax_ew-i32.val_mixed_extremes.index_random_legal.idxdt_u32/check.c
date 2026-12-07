#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_mixed_extremes.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U, 0x3caf37a0U};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x7fffffffU, 0x7fffffffU, 0x00000001U, 0x00000000U, 0x00000001U, 0x7fffffffU, 0x00000000U, 0xffffffffU, 0x80000000U, 0x7fffffffU, 0xffffffffU, 0x80000000U, 0xffffffffU, 0x7fffffffU, 0x00000000U};
_Alignas(16) static const uint32_t in_indices[16] = {0xd384b250U, 0xc7d801baU, 0x8b98d4b8U, 0xea75c689U, 0xd836a6fbU, 0x9dde1f91U, 0xdb428f3fU, 0x3430ac2dU, 0x7eff9af8U, 0x8a20970bU, 0xa3bd0511U, 0x64f50c0aU, 0x848d3eadU, 0x2186e370U, 0x21c09e62U, 0xdff8c1e1U};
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
