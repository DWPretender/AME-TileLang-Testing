#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_reduction_adversarial.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU, 0xc1bccc8fU};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x00000001U, 0x00000002U, 0x00000001U, 0x00000001U, 0x00000002U, 0x00000001U, 0xffffffffU, 0x00000002U, 0x00000001U, 0xffffffffU, 0x00000001U, 0x00000001U, 0xffffffffU, 0x00000001U, 0x00000002U};
_Alignas(16) static const uint32_t in_indices[16] = {0xa0f32760U, 0x5c67884fU, 0x4eaf653fU, 0xbedd52c2U, 0x231bb968U, 0xd1953c08U, 0x4643997aU, 0x35f6b289U, 0xec9c98a9U, 0x386a0774U, 0x7566acd2U, 0x46920ea3U, 0xbc29f5acU, 0x1e8dd325U, 0xe1ebd7cbU, 0x517e8e79U};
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
