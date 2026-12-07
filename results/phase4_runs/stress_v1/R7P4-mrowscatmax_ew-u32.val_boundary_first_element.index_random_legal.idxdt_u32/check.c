#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_boundary_first_element.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU, 0x4d97b16bU};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x000001feU, 0x000001feU, 0x000001feU, 0xffffffffU, 0x000001feU, 0x000001feU, 0x000001feU, 0xffffffffU, 0x000001feU, 0x000001feU, 0x000001feU, 0xffffffffU, 0x000001feU, 0x000001feU, 0x000001feU};
_Alignas(16) static const uint32_t in_indices[16] = {0x612255ebU, 0x5098c9efU, 0x84c03e05U, 0xe2638fa5U, 0xb9b7511dU, 0x515d69e6U, 0xd319e57bU, 0x2207a765U, 0x5ea60cc9U, 0x91ebf3a4U, 0x2247b979U, 0x1009f066U, 0x57961168U, 0xe24af79fU, 0x0603a04eU, 0x62aa58ceU};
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
