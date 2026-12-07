#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-mrowscatadd_ew-u32.random1";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x00000000U, 0xfffffff8U, 0x00000005U, 0xfffffffbU, 0x00000000U, 0xfffffffcU, 0x00000006U, 0x00000001U, 0x00000007U, 0xfffffff9U, 0x00000000U, 0x00000004U, 0xffffffffU, 0xfffffffcU, 0xfffffffeU, 0x00000004U};
_Alignas(16) static const uint32_t in_values[16] = {0x00000000U, 0x00000005U, 0x00000001U, 0x00000004U, 0x00000004U, 0x00000000U, 0x00000004U, 0xfffffffaU, 0xfffffff9U, 0xfffffffeU, 0x00000003U, 0x00000004U, 0xfffffffaU, 0x00000006U, 0xffffffffU, 0xfffffff9U};
_Alignas(16) static const uint32_t in_indices[16] = {0x1291a746U, 0x5315f984U, 0x772dc689U, 0x28789070U, 0x8ce8ea8aU, 0x8bc5d21bU, 0xfa811f8aU, 0xe8fca6c1U, 0x3fe8927aU, 0x7baeae5dU, 0xa6821c97U, 0x23380201U, 0xa6221bf7U, 0x22c24884U, 0xdac4fb0eU, 0xdccabb15U};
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
    probe_mrowscatadd_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
