#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_dense_nonzero.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU, 0x4ae56a3fU};
_Alignas(16) static const uint32_t in_values[16] = {0x1a28a87dU, 0xfff1506dU, 0xaa95dae5U, 0x454fa53eU, 0xa155492cU, 0x3727ad71U, 0xfcce6b29U, 0x48767305U, 0xd363314bU, 0x75e08bfeU, 0x48b84ffdU, 0xb78ef074U, 0xe986825bU, 0x918801e0U, 0xbae424d0U, 0x7b7a62a0U};
_Alignas(16) static const uint32_t in_indices[16] = {0x7f6a5555U, 0x18ba6c05U, 0x1659f762U, 0x804225e3U, 0x8183af46U, 0x4f750985U, 0x558fce3eU, 0x6ec4ff2cU, 0x29277618U, 0x0d385466U, 0x5354ae4aU, 0x3168d7a5U, 0xb09fa5d8U, 0xea2c9ba4U, 0xccd786d6U, 0xfbd110e6U};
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
