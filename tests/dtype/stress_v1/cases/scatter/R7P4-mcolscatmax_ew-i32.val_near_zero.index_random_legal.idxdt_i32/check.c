#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_near_zero.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U, 0x094e18d2U};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0xfffffffeU, 0x00000003U, 0x00000003U, 0xfffffffeU, 0x00000003U, 0x00000003U, 0xfffffffeU, 0x00000001U, 0x00000002U, 0xfffffffeU, 0xfffffffeU, 0x00000000U, 0xfffffffdU, 0xfffffffdU, 0x00000001U};
_Alignas(16) static const uint32_t in_indices[16] = {0xd313277aU, 0x3179f064U, 0x5931fb5dU, 0x31c6555bU, 0xa4b4efbdU, 0x4b541fa9U, 0xab56faddU, 0xbcef02ccU, 0xaefeca03U, 0xf9041975U, 0xf905efd0U, 0xb01d1b0dU, 0xbae3e2a9U, 0x9bbfc06bU, 0xae23a3d1U, 0xd0cec101U};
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
