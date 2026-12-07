#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-f32.val_denormals.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U};
_Alignas(16) static const uint32_t in_values[16] = {0x001be2c1U, 0x0047df10U, 0x8058032bU, 0x0015a257U, 0x000d24c9U, 0x805547f9U, 0x803500f5U, 0x00705939U, 0x001104d3U, 0x806b2437U, 0x007f5d5dU, 0x802d6f6bU, 0x801ffde4U, 0x002bdb51U, 0x0045e63dU, 0x001c101cU};
_Alignas(16) static const uint32_t in_indices[16] = {0xfc39d641U, 0x46d0bb9dU, 0x459fbea8U, 0x06972b92U, 0x12278062U, 0x84f2d940U, 0xbc95c25dU, 0xd567d93eU, 0x1c27991fU, 0x33a0e27fU, 0x75dd8376U, 0x2303fb24U, 0xf8eb4ed4U, 0x9b884d8fU, 0xede10dafU, 0xfb986a35U};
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
