#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_reduction_adversarial.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U, 0x4fcdbd48U};
_Alignas(16) static const uint32_t in_values[16] = {0x7fffffffU, 0x00000001U, 0x00000001U, 0x80000000U, 0x00000001U, 0x00000001U, 0x80000000U, 0x7fffffffU, 0x00000001U, 0x80000000U, 0x7fffffffU, 0x00000001U, 0x80000000U, 0x7fffffffU, 0x00000001U, 0x00000001U};
_Alignas(16) static const uint32_t in_indices[16] = {0x7261d4d0U, 0x69be4917U, 0xac6dac12U, 0xe1128e1aU, 0x9f535ba2U, 0x03504b10U, 0x5970dd6bU, 0x79cfdc43U, 0x183987e8U, 0x344651a8U, 0x9c8739d5U, 0xf7ff610eU, 0x8eff7243U, 0x076985c1U, 0x2f748285U, 0x46284e26U};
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
