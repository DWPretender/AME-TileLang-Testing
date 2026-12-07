#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-f32.val_all_negative.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U};
_Alignas(16) static const uint32_t in_values[16] = {0xbe800000U, 0xc4800000U, 0xf1800000U, 0xc0000000U, 0xc1800000U, 0xbfc00000U, 0xc0400000U, 0xc4800000U, 0xba800000U, 0xbe800000U, 0xbe800000U, 0xc1800000U, 0xc0000000U, 0xc0000000U, 0x8d800000U, 0xc4800000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x0098c91fU, 0x195ce122U, 0xa8f76a98U, 0x17d83046U, 0xc441fa62U, 0x2c67d89aU, 0x26d91b78U, 0xe754b7fbU, 0x8a7bfef7U, 0xa6a4b9f7U, 0x3432f383U, 0x067bfe91U, 0x1dd0584fU, 0x27136f62U, 0x5650bae0U, 0x891939edU};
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
