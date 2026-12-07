#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-u32.val_dense_nonzero.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U, 0x73f72ad0U};
_Alignas(16) static const uint32_t in_values[16] = {0x0cfc7a93U, 0xa924e69bU, 0x9624df09U, 0xc0883284U, 0xc5142fabU, 0x372e77aaU, 0x75e582aaU, 0xdd0c7eb4U, 0x51894608U, 0x94de7f56U, 0x97e6fff6U, 0xd9bfc5ecU, 0x3ad4d3a0U, 0x65a1c575U, 0xf933ea17U, 0xa2650f76U};
_Alignas(16) static const uint32_t in_indices[16] = {0xb1d666e5U, 0x84f32c2dU, 0xf4b7f5ddU, 0xac4008f6U, 0xe0730a39U, 0x5cde68d5U, 0xd6afd66eU, 0xecc8715fU, 0xc5c4dcc0U, 0xde651539U, 0x5018fbb9U, 0x694b7b9fU, 0xa46596a0U, 0x9cda8a84U, 0x05e203b3U, 0xc05f44f8U};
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
