#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-f32.val_all_negative.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U, 0x26800000U};
_Alignas(16) static const uint32_t in_values[16] = {0xbfc00000U, 0xc0000000U, 0xc0e00000U, 0xccbebc20U, 0xccbebc20U, 0xba800000U, 0xba800000U, 0xba800000U, 0xba800000U, 0xc4800000U, 0xf1800000U, 0xc0e00000U, 0xbf800000U, 0xbfc00000U, 0xbf000000U, 0xc0000000U};
_Alignas(16) static const uint32_t in_indices[16] = {0xce35abbfU, 0xeddc17a8U, 0x6b2c0162U, 0xf69684f8U, 0xd2b4332eU, 0xc2cd505dU, 0x591a9658U, 0x14e07d2fU, 0x097536b0U, 0x67c7c650U, 0xe7f36744U, 0xcd8a25b5U, 0xc78b0b08U, 0xd50b919dU, 0x86ac2f81U, 0x80fa3b74U};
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
