#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-mrowscatadd_ew-f32.random0";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x41000000U, 0x40800000U, 0xc0400000U, 0x40400000U, 0x40e00000U, 0xbf000000U, 0x41000000U, 0xc1800000U, 0x41000000U, 0x3f000000U, 0x41000000U, 0x3e800000U, 0x40400000U, 0x00000000U, 0xbf800000U, 0x3e800000U};
_Alignas(16) static const uint32_t in_values[16] = {0x00000000U, 0x41800000U, 0x00000000U, 0x41800000U, 0xc0400000U, 0x3f000000U, 0x40800000U, 0xc0a00000U, 0x41000000U, 0x3e800000U, 0x40e00000U, 0xc0a00000U, 0xc0e00000U, 0x3f800000U, 0xc0a00000U, 0x3f800000U};
_Alignas(16) static const uint32_t in_indices[16] = {0xf7eb08dfU, 0x8f63621aU, 0xd8397bd3U, 0xed90d658U, 0x20b9f9e7U, 0xb12c1ad7U, 0x7381f2d4U, 0xd48e756eU, 0x5667308aU, 0x9b32ed5eU, 0xf8e6bb36U, 0xeef22ab2U, 0x39b6dc67U, 0xae0f3592U, 0xbbe104d2U, 0x8483272fU};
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
