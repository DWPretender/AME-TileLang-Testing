#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_alternating_sign.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U, 0x05b82682U};
_Alignas(16) static const uint32_t in_values[16] = {0x4b3e3645U, 0xfdf93746U, 0x3407489cU, 0xa94e8383U, 0x6c1360c1U, 0xa9d6b42fU, 0x6a2eff39U, 0xc1c18d34U, 0x0c5c2df3U, 0xdb22b6deU, 0x466cb43bU, 0x9a75d6c4U, 0x3ad1fcd5U, 0xee476a3dU, 0x6c092734U, 0xe6fca513U};
_Alignas(16) static const uint32_t in_indices[16] = {0xfb7cddfbU, 0x5a4fcc9eU, 0xc0afcedcU, 0x96bcd202U, 0xcb652fc0U, 0x8dc13b69U, 0xdd30c61eU, 0xa392ec99U, 0x5e0c994bU, 0xc82ab0f1U, 0x3f0f0653U, 0x238c16efU, 0x888a8f5fU, 0xf579064bU, 0x54078768U, 0x1e42dc03U};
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
