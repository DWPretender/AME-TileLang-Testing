#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-mcolunzip_ew-f32.random0";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolunzip_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst0[16] = {0xf0a8dbf6U, 0xb8084689U, 0x0a90e755U, 0xe6b44436U, 0xa734a060U, 0xbc7ec8dfU, 0xe63930d7U, 0x5cda05f3U, 0xbf3b7a83U, 0xe3180e22U, 0xfd89391cU, 0x32afab4cU, 0x2b8762f9U, 0xda20d4a9U, 0xc719d336U, 0xca6adb63U};
_Alignas(16) static uint32_t in_dst1[16] = {0x1284e192U, 0x3478fd56U, 0xda50eca3U, 0x9a04cd4dU, 0x59b9f9c2U, 0x974358faU, 0x6a0bb1deU, 0x673a698aU, 0xb3f63d27U, 0x2a892da2U, 0xbade36aaU, 0xd9b479b6U, 0x4475cf65U, 0x103bdfbcU, 0xff08175fU, 0x45661793U};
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
