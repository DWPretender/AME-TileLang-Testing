#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-XF-mcolid_ew__mcolunzip_ew__o0_to_dst1";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_r7_xf_mcolid_ew_mcolunzip_ew_o0_to_dst1(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static const uint32_t in_s1_dst0[16] = {0x00000b7cU, 0x00000b7dU, 0x00000b7eU, 0x00000b7fU, 0x00000b80U, 0x00000b81U, 0x00000b82U, 0x00000b83U, 0x00000b84U, 0x00000b85U, 0x00000b86U, 0x00000b87U, 0x00000b88U, 0x00000b89U, 0x00000b8aU, 0x00000b8bU};
_Alignas(16) static uint32_t out0[16] = {0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU};
_Alignas(16) static uint32_t out1[16] = {0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU};
_Alignas(16) static uint32_t out2[16] = {0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU, 0xCDCDCDCDU};

int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
        return 2;
    }
    fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_r7_xf_mcolid_ew_mcolunzip_ew_o0_to_dst1((uint32_t *)in_s1_dst0, out0, out1, out2);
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
    fprintf(stderr, "IN_S1_DST0=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_s1_dst0[i]);
    fprintf(stderr, "\n");
    return 0;
}
