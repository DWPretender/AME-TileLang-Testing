#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-mcolscatadd_ew-i32.random0";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x00000002U, 0x00000004U, 0x00000002U, 0x00000004U, 0x00000006U, 0x00000004U, 0x00000001U, 0xfffffff8U, 0x00000000U, 0x00000005U, 0x00000003U, 0x00000001U, 0x00000005U, 0x00000002U, 0x00000007U, 0xfffffff8U};
_Alignas(16) static const uint32_t in_values[16] = {0x00000002U, 0xfffffffbU, 0x00000005U, 0x00000006U, 0xfffffff8U, 0x00000006U, 0x00000000U, 0xffffffffU, 0xfffffffdU, 0x00000004U, 0xfffffffeU, 0xfffffffaU, 0xfffffffaU, 0x00000005U, 0xfffffffeU, 0x00000004U};
_Alignas(16) static const uint32_t in_indices[16] = {0x1a6dc5c6U, 0x9ba4aef1U, 0x1fec0884U, 0x0ed429d4U, 0x98560e3bU, 0x4f6f418cU, 0xde33e1f7U, 0xa9d87ae3U, 0x5aab0e1dU, 0x0767b400U, 0x0faff87cU, 0x3f88b921U, 0x3ea45400U, 0x74b0a3cdU, 0x4ee113e5U, 0xe9733228U};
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
