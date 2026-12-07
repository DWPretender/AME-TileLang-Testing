#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolzip_ew-i32.all_negative__all_positive";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolzip_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst0[16] = {0xb1f95094U, 0xa0944529U, 0x959d98baU, 0x82d4d2e8U, 0xd10a3a54U, 0xdfe6a783U, 0x8b2498feU, 0x98cf077eU, 0xefb08b96U, 0xaca9ae5dU, 0x92bfa0c6U, 0xe2d99796U, 0x9c9df49cU, 0xb5e222acU, 0x9d984b08U, 0xd4577927U};
_Alignas(16) static uint32_t in_dst1[16] = {0x615e33e1U, 0x4089e707U, 0x738354fdU, 0x588bcd6dU, 0x5043b193U, 0x2e180defU, 0x590c7928U, 0x1a715bd9U, 0x0d01271aU, 0x398292b4U, 0x1ebd2c01U, 0x4ad384bdU, 0x62435536U, 0x448fc7ceU, 0x2395a4edU, 0x70e0cb37U};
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
    probe_mcolzip_ew((uint32_t *)in_dst0, (uint32_t *)in_dst1, out0, out1);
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
