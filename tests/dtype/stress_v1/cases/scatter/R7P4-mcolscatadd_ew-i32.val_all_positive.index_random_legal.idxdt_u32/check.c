#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-i32.val_all_positive.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U, 0x358d7905U};
_Alignas(16) static const uint32_t in_values[16] = {0x3475f717U, 0x416a4cd1U, 0x7b353e95U, 0x47194036U, 0x3d1509a3U, 0x3f24b864U, 0x3a53f64dU, 0x6c11fdb8U, 0x26aec018U, 0x3ac80983U, 0x4da1be73U, 0x13028af9U, 0x7ae2b317U, 0x3d4d1e66U, 0x51e4fd58U, 0x561ed2d8U};
_Alignas(16) static const uint32_t in_indices[16] = {0x3a4755e6U, 0x29829c18U, 0x33a1ecf7U, 0x266169a8U, 0xac113e51U, 0x418753f2U, 0x2309a19fU, 0xe5778879U, 0x24339c43U, 0x1ea31ac4U, 0xfdca9604U, 0xf5dde016U, 0xb4218a57U, 0xc2153b91U, 0xf3c4ea78U, 0x08ba7761U};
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
    probe_mcolscatadd_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
