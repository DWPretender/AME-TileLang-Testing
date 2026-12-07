#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-u32.val_reduction_adversarial.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U, 0xc7ae0d40U};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x00000001U, 0x00000002U, 0x00000001U, 0x00000001U, 0x00000002U, 0x00000001U, 0xffffffffU, 0x00000002U, 0x00000001U, 0xffffffffU, 0x00000001U, 0x00000001U, 0xffffffffU, 0x00000001U, 0x00000002U};
_Alignas(16) static const uint32_t in_indices[16] = {0xc2ecb313U, 0x3085bf06U, 0x6eb57eb4U, 0xd102c3c0U, 0xa0c23588U, 0xe901bdd3U, 0x1fb8e6e7U, 0xcef26d1dU, 0x952e16d4U, 0x35ffa975U, 0xa6b69b2bU, 0xa0a56fceU, 0xbb3fedd7U, 0x6ccb39aaU, 0xa1886a8fU, 0xd52460ccU};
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
    probe_mcolscatadd_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
