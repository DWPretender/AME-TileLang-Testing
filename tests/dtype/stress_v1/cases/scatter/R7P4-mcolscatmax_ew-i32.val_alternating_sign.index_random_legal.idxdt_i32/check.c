#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_alternating_sign.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U, 0x59afc7a6U};
_Alignas(16) static const uint32_t in_values[16] = {0x4c432edaU, 0xb89a0105U, 0x067bdb22U, 0xa6606981U, 0x0e2b1f29U, 0x87392afaU, 0x4ab8afa7U, 0x87c6be95U, 0x503d3d43U, 0xeb093c22U, 0x266790c3U, 0xd5955ba3U, 0x6a8764b9U, 0xc488d66eU, 0x3416e739U, 0xf7af8f93U};
_Alignas(16) static const uint32_t in_indices[16] = {0xec9ccfdeU, 0xbb334121U, 0x383c3ddeU, 0x486f9bcbU, 0x99d8339cU, 0xf1187059U, 0xcacc65efU, 0x005d2f20U, 0xee478faaU, 0x8971c303U, 0x5939e2e1U, 0xd7111c1fU, 0x5f367798U, 0xbffafbd9U, 0x7a166b40U, 0xa4305dfaU};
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
