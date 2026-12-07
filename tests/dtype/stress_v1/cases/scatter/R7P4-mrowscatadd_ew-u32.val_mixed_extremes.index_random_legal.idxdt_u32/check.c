#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-u32.val_mixed_extremes.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U, 0x689061e4U};
_Alignas(16) static const uint32_t in_values[16] = {0x00000001U, 0x00000000U, 0x00000001U, 0x80000000U, 0xffffffffU, 0x80000000U, 0x80000000U, 0x00000000U, 0xffffffffU, 0x80000000U, 0xffffffffU, 0xffffffffU, 0x00000000U, 0x00000001U, 0xffffffffU, 0x80000000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x2a0dce35U, 0x10a2e299U, 0x7d9519d3U, 0x1a830d20U, 0xc130370fU, 0x26f4d2e2U, 0x24a53789U, 0xe4bfa3aeU, 0x5b707d61U, 0x0c5af185U, 0x9ecbe440U, 0x99b1142aU, 0x3163434dU, 0x2e89e2e0U, 0x0d751fe3U, 0x2f7ae68bU};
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
    probe_mrowscatadd_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
