#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-f32.val_all_positive.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U};
_Alignas(16) static const uint32_t in_values[16] = {0x3fc00000U, 0x3fc00000U, 0x40e00000U, 0x71800000U, 0x41800000U, 0x0d800000U, 0x3f800000U, 0x3fc00000U, 0x44800000U, 0x4cbebc20U, 0x3f000000U, 0x0d800000U, 0x40e00000U, 0x3f800000U, 0x3f800000U, 0x3a800000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x561cd5c5U, 0x0d9de0b3U, 0x832ace81U, 0xdec72160U, 0x38ee6083U, 0x68458b66U, 0xe8f3fb17U, 0xc1a5dca4U, 0x961743b4U, 0x4144c1d6U, 0xd7eb500dU, 0xfafa1f9bU, 0x39cf5253U, 0xea40d801U, 0x808251d2U, 0x35441683U};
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
