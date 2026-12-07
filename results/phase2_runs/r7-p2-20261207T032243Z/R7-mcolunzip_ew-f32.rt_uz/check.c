#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-mcolunzip_ew-f32.rt_uz";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolunzip_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst0[16] = {0x3f800000U, 0x40000000U, 0x40400000U, 0x40800000U, 0x40a00000U, 0x40c00000U, 0x40e00000U, 0x41000000U, 0x41100000U, 0x41200000U, 0x41300000U, 0x41400000U, 0x41500000U, 0x41600000U, 0x41700000U, 0x41800000U};
_Alignas(16) static uint32_t in_dst1[16] = {0xc2c80000U, 0xc2ca0000U, 0xc2cc0000U, 0xc2ce0000U, 0xc2d00000U, 0xc2d20000U, 0xc2d40000U, 0xc2d60000U, 0xc2d80000U, 0xc2da0000U, 0xc2dc0000U, 0xc2de0000U, 0xc2e00000U, 0xc2e20000U, 0xc2e40000U, 0xc2e60000U};
_Alignas(16) static uint32_t out0[16] = {0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU};
_Alignas(16) static uint32_t out1[16] = {0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU};
_Alignas(16) static uint32_t out2[16] = {0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU};
_Alignas(16) static uint32_t out3[16] = {0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU};
int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
        return 2;
    }
    fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_mcolunzip_ew((uint32_t *)in_dst0, (uint32_t *)in_dst1, out0, out1, out2, out3);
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
    fprintf(stderr, "OUT2=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", out2[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "OUT3=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", out3[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_DST0=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_dst0[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_DST1=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_dst1[i]);
    fprintf(stderr, "\n");
    return 0;
}
