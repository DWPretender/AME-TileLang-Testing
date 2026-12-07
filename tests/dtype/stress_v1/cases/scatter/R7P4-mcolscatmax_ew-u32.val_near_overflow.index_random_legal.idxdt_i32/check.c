#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_near_overflow.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U, 0x15ca5916U};
_Alignas(16) static const uint32_t in_values[16] = {0xfffffffdU, 0xfffffffeU, 0x00000002U, 0xfffffffdU, 0xfffffffdU, 0xffffffffU, 0xffffffffU, 0x00000002U, 0x00000000U, 0x00000001U, 0x00000002U, 0x00000002U, 0x00000002U, 0x00000000U, 0x00000000U, 0x00000000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x7321afd0U, 0x2762856bU, 0x9dbc1bb6U, 0xe9724f03U, 0x7925dabaU, 0xf3de51b5U, 0xbdf30bdeU, 0x7c9437d0U, 0xb34257dbU, 0x416b4c0cU, 0xddafc7e2U, 0xe282ab36U, 0x3285abf4U, 0x5a2a463cU, 0x805d582bU, 0x0bd30c09U};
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
    probe_mcolscatmax_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
