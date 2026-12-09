#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolunzip_ew-i32.large_magnitude__mixed_extremes";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolunzip_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst0[16] = {0x714fda93U, 0x6ffd3aa4U, 0x6a07ccd4U, 0x7cfa89dbU, 0x90b85800U, 0x84010e86U, 0x8ab810e7U, 0x828078a6U, 0x82846b7aU, 0x6ca56c49U, 0x55c16198U, 0xb41a2b6fU, 0xb4ea9234U, 0x81c5f646U, 0x5142694bU, 0x7dceef85U};
_Alignas(16) static uint32_t in_dst1[16] = {0xffffffffU, 0x80000000U, 0xffffffffU, 0x7fffffffU, 0x7fffffffU, 0x7fffffffU, 0xffffffffU, 0x7fffffffU, 0x80000000U, 0x80000000U, 0x7fffffffU, 0x00000000U, 0x80000000U, 0x00000001U, 0xffffffffU, 0xffffffffU};
_Alignas(16) static uint32_t out0[16] = {0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU};
_Alignas(16) static uint32_t out1[16] = {0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU};
int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
        return 2;
    }
    fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_mcolunzip_ew((uint32_t *)in_dst0, (uint32_t *)in_dst1, out0, out1);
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
    fprintf(stderr, "OUT1=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", out1[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_DST0=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_dst0[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_DST1=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_dst1[i]);
    fprintf(stderr, "\n");
    return 0;
}
