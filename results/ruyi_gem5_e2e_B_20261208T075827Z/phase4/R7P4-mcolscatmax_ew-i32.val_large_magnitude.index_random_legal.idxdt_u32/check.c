#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_large_magnitude.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U, 0x0f6519d8U};
_Alignas(16) static const uint32_t in_values[16] = {0xa4ce02daU, 0x76b6f49aU, 0xa8a1bbe4U, 0x9cbf6f0bU, 0x40c3a249U, 0xbb0604d5U, 0x9733056dU, 0x68419eb1U, 0x4fe7bd8fU, 0x96f5e6b5U, 0x825f4875U, 0x9675f38aU, 0x52daf769U, 0xb0d81857U, 0x92856a2eU, 0xb3583abcU};
_Alignas(16) static const uint32_t in_indices[16] = {0xd8db9989U, 0x09dac4a1U, 0xec96a28bU, 0xc8e308eeU, 0xe06b18c7U, 0xb02a25afU, 0xd087e5ffU, 0x53ac8426U, 0x8bc285c3U, 0xc62bdb98U, 0x6ad9d87bU, 0x95dbd324U, 0xe9badd25U, 0xfa7ed677U, 0xc5edf07cU, 0x0079e6e4U};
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
