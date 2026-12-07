#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_boundary_first_element.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U, 0x1ebb3b12U};
_Alignas(16) static const uint32_t in_values[16] = {0x7fffffffU, 0x000002b0U, 0x000002b0U, 0x000002b0U, 0x7fffffffU, 0x000002b0U, 0x000002b0U, 0x000002b0U, 0x7fffffffU, 0x000002b0U, 0x000002b0U, 0x000002b0U, 0x7fffffffU, 0x000002b0U, 0x000002b0U, 0x000002b0U};
_Alignas(16) static const uint32_t in_indices[16] = {0xd10f4d93U, 0x4b842b42U, 0x26e7b782U, 0x8cca1706U, 0xc81c4ba9U, 0x84b58f80U, 0xe0b6e837U, 0x8d11cff2U, 0xdaad4858U, 0x1f0cd8b3U, 0x9dd28049U, 0x1a7b611cU, 0x662db8b2U, 0x0c2ee576U, 0xd9863260U, 0xf465029aU};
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
