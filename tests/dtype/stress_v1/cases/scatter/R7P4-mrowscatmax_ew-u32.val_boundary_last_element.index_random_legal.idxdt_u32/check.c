#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_boundary_last_element.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U, 0x763b1571U};
_Alignas(16) static const uint32_t in_values[16] = {0x00000391U, 0x00000391U, 0x00000391U, 0xffffffffU, 0x00000391U, 0x00000391U, 0x00000391U, 0xffffffffU, 0x00000391U, 0x00000391U, 0x00000391U, 0xffffffffU, 0x00000391U, 0x00000391U, 0x00000391U, 0xffffffffU};
_Alignas(16) static const uint32_t in_indices[16] = {0x91780c6fU, 0x918ee721U, 0xdb885a36U, 0x15ab5bfdU, 0x2be3a082U, 0xe4350ae2U, 0xd1f9c83eU, 0x8bf581c8U, 0x2e340b9fU, 0xa19b1f51U, 0x566d7b81U, 0x5a843d66U, 0x787fb26aU, 0x69565a67U, 0xc017a166U, 0x35d913b3U};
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
