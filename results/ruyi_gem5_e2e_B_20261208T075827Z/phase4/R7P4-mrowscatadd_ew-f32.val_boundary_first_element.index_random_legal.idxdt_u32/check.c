#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-f32.val_boundary_first_element.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U};
_Alignas(16) static const uint32_t in_values[16] = {0x7f7fffffU, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x7f7fffffU, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x7f7fffffU, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x7f7fffffU, 0x3f800000U, 0x3f800000U, 0x3f800000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x78336c02U, 0x136a408eU, 0x780ac305U, 0xc4e84d05U, 0x34693f2dU, 0x3af33737U, 0x99cb5807U, 0xe1005572U, 0xa7cd6b2aU, 0xd74cd2e6U, 0x5839c06bU, 0x3d9307faU, 0x037c00b0U, 0xed688beaU, 0x7dd3b0aeU, 0xb4794931U};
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
