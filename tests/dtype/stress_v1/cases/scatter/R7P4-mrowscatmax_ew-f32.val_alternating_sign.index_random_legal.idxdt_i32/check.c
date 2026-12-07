#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-f32.val_alternating_sign.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U, 0x3f800000U};
_Alignas(16) static const uint32_t in_values[16] = {0x3f800000U, 0xc4800000U, 0x4cbebc20U, 0xc1800000U, 0x40e00000U, 0xbf800000U, 0x41800000U, 0xba800000U, 0x41800000U, 0xc4800000U, 0x44800000U, 0xbe800000U, 0x71800000U, 0xbf800000U, 0x44800000U, 0xc0400000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x306d572bU, 0x2cc1b7a8U, 0xe2ec32a5U, 0xa5f748b7U, 0xddc5dab9U, 0xf6c5ade0U, 0x75ddb6a2U, 0x45c2fdf2U, 0xaf8af40dU, 0xfc293b52U, 0x17a50725U, 0xa52c674dU, 0xbcb081a1U, 0x4672cdfeU, 0x22364dbcU, 0x529bfa5cU};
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
