#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-XF-mcolscatadd_ew__mcolunzip_ew__o0_to_dst0";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_r7_xf_mcolscatadd_ew_mcolunzip_ew_o0_to_dst0(uint32_t *, uint32_t *, uint32_t *, uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static const uint32_t in_s0_dst[16] = {0x000007b9U, 0x000007baU, 0x000007bbU, 0x000007bcU, 0x000007bdU, 0x000007beU, 0x000007bfU, 0x000007c0U, 0x000007c1U, 0x000007c2U, 0x000007c3U, 0x000007c4U, 0x000007c5U, 0x000007c6U, 0x000007c7U, 0x000007c8U};
_Alignas(16) static const uint32_t in_s0_values[16] = {0x00000671U, 0x00000672U, 0x00000673U, 0x00000674U, 0x00000675U, 0x00000676U, 0x00000677U, 0x00000678U, 0x00000679U, 0x0000067aU, 0x0000067bU, 0x0000067cU, 0x0000067dU, 0x0000067eU, 0x0000067fU, 0x00000680U};
_Alignas(16) static const uint32_t in_s0_indices[16] = {0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U, 0x00000001U};
_Alignas(16) static const uint32_t in_s1_dst1[16] = {0x000007daU, 0x000007dbU, 0x000007dcU, 0x000007ddU, 0x000007deU, 0x000007dfU, 0x000007e0U, 0x000007e1U, 0x000007e2U, 0x000007e3U, 0x000007e4U, 0x000007e5U, 0x000007e6U, 0x000007e7U, 0x000007e8U, 0x000007e9U};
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
    probe_r7_xf_mcolscatadd_ew_mcolunzip_ew_o0_to_dst0((uint32_t *)in_s0_dst, (uint32_t *)in_s0_values, (uint32_t *)in_s0_indices, (uint32_t *)in_s1_dst1, out0, out1, out2);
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
    fprintf(stderr, "IN_S0_DST=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_s0_dst[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_S0_VALUES=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_s0_values[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_S0_INDICES=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_s0_indices[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_S1_DST1=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_s1_dst1[i]);
    fprintf(stderr, "\n");
    return 0;
}
