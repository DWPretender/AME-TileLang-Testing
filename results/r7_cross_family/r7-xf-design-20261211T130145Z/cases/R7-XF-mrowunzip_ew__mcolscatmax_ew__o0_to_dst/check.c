#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-XF-mrowunzip_ew__mcolscatmax_ew__o0_to_dst";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_r7_xf_mrowunzip_ew_mcolscatmax_ew_o0_to_dst(uint32_t *, uint32_t *, uint32_t *, uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static const uint32_t in_s0_dst0[16] = {0x00000794U, 0x00000795U, 0x00000796U, 0x00000797U, 0x00000798U, 0x00000799U, 0x0000079aU, 0x0000079bU, 0x0000079cU, 0x0000079dU, 0x0000079eU, 0x0000079fU, 0x000007a0U, 0x000007a1U, 0x000007a2U, 0x000007a3U};
_Alignas(16) static const uint32_t in_s0_dst1[16] = {0x000003f2U, 0x000003f3U, 0x000003f4U, 0x000003f5U, 0x000003f6U, 0x000003f7U, 0x000003f8U, 0x000003f9U, 0x000003faU, 0x000003fbU, 0x000003fcU, 0x000003fdU, 0x000003feU, 0x000003ffU, 0x00000400U, 0x00000401U};
_Alignas(16) static const uint32_t in_s1_values[16] = {0x00000a59U, 0x00000a5aU, 0x00000a5bU, 0x00000a5cU, 0x00000a5dU, 0x00000a5eU, 0x00000a5fU, 0x00000a60U, 0x00000a61U, 0x00000a62U, 0x00000a63U, 0x00000a64U, 0x00000a65U, 0x00000a66U, 0x00000a67U, 0x00000a68U};
_Alignas(16) static const uint32_t in_s1_indices[16] = {0x00000000U, 0x00000001U, 0x00000002U, 0x00000003U, 0x00000000U, 0x00000001U, 0x00000002U, 0x00000003U, 0x00000000U, 0x00000001U, 0x00000002U, 0x00000003U, 0x00000000U, 0x00000001U, 0x00000002U, 0x00000003U};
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
    probe_r7_xf_mrowunzip_ew_mcolscatmax_ew_o0_to_dst((uint32_t *)in_s0_dst0, (uint32_t *)in_s0_dst1, (uint32_t *)in_s1_values, (uint32_t *)in_s1_indices, out0, out1, out2);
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
    fprintf(stderr, "IN_S0_DST0=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_s0_dst0[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_S0_DST1=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_s0_dst1[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_S1_VALUES=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_s1_values[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_S1_INDICES=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_s1_indices[i]);
    fprintf(stderr, "\n");
    return 0;
}
