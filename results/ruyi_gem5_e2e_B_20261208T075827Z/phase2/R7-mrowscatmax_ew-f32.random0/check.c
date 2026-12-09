#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-mrowscatmax_ew-f32.random0";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xc0000000U, 0x40a00000U, 0xc0000000U, 0x40000000U, 0x3e800000U, 0xc1800000U, 0x40a00000U, 0x3e800000U, 0x40e00000U, 0x40400000U, 0x00000000U, 0x00000000U, 0x40000000U, 0xc1800000U, 0x00000000U, 0x41000000U};
_Alignas(16) static const uint32_t in_values[16] = {0x40e00000U, 0x41800000U, 0xc0000000U, 0x3e800000U, 0xc0a00000U, 0x41000000U, 0xbf000000U, 0xc0400000U, 0x41800000U, 0x40e00000U, 0x3f800000U, 0xc1800000U, 0x41800000U, 0xc1800000U, 0xc1800000U, 0x40400000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x9b7991b0U, 0x4bebba0dU, 0xcd5a73bdU, 0x1f552356U, 0x348c0bfdU, 0xabaef07cU, 0xc666f157U, 0x3f053caaU, 0x92675d9bU, 0xe9115612U, 0x860d445cU, 0xa27de602U, 0xf940dcaeU, 0xadd2865dU, 0x29f8b523U, 0x8e9c00a3U};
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
    probe_mrowscatmax_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
