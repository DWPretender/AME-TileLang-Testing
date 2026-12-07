#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-u32.val_dense_nonzero.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU, 0xb726878bU};
_Alignas(16) static const uint32_t in_values[16] = {0x2970f2a3U, 0xbee6285bU, 0xab4d17f8U, 0xba258b9cU, 0x71d8d2d7U, 0x8a945571U, 0xcbefe55fU, 0x1a8f6165U, 0xcd235674U, 0x84cfdbddU, 0xb0c938b2U, 0xc89c32dfU, 0x05d6f3e9U, 0x56ca1531U, 0x448a6bb8U, 0xdc4734c7U};
_Alignas(16) static const uint32_t in_indices[16] = {0x0444465aU, 0xc8c531b1U, 0x42c2fc47U, 0xa1c71026U, 0x2af8d6d1U, 0xc8ee113cU, 0x995a005bU, 0x2f55ec40U, 0x16769579U, 0x541beed9U, 0xd559ac33U, 0x2af01dc4U, 0x26ee7cbbU, 0x541f473fU, 0xf72c3c80U, 0x93017e87U};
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
