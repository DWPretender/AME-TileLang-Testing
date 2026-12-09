#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-i32.val_mixed_extremes.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U, 0x7f80c944U};
_Alignas(16) static const uint32_t in_values[16] = {0x7fffffffU, 0xffffffffU, 0x00000000U, 0x80000000U, 0x00000001U, 0x00000000U, 0x80000000U, 0x00000001U, 0xffffffffU, 0x00000001U, 0xffffffffU, 0xffffffffU, 0x7fffffffU, 0x00000000U, 0x00000001U, 0xffffffffU};
_Alignas(16) static const uint32_t in_indices[16] = {0xd9bfe8e0U, 0x38376fd8U, 0xf9989b4eU, 0x91045eb9U, 0xc9ffa9d8U, 0x772d1b7fU, 0x03e60dcbU, 0xc02be178U, 0xd1bab7eaU, 0xc41dfb70U, 0x5d337266U, 0x5e4c1d97U, 0xf592a53dU, 0x93a2c11fU, 0x1ba381dbU, 0x3f893cecU};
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
