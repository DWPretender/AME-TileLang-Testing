#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_mixed_extremes.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U, 0x2fed9308U};
_Alignas(16) static const uint32_t in_values[16] = {0x00000001U, 0x00000000U, 0x80000000U, 0x00000000U, 0x00000000U, 0xffffffffU, 0x80000000U, 0x7fffffffU, 0x80000000U, 0x00000001U, 0x7fffffffU, 0x80000000U, 0x7fffffffU, 0x00000001U, 0xffffffffU, 0xffffffffU};
_Alignas(16) static const uint32_t in_indices[16] = {0xc9dba858U, 0xcbc3c70eU, 0x92a4af94U, 0x1ab333baU, 0x30881ca5U, 0x52d26963U, 0x8a0de944U, 0xd458d75cU, 0xf3f82f96U, 0xb0a5ee7dU, 0x8a7d8333U, 0x85b151e8U, 0x9f989aa8U, 0x5493b72eU, 0x7025ca8cU, 0x10dd3f19U};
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
