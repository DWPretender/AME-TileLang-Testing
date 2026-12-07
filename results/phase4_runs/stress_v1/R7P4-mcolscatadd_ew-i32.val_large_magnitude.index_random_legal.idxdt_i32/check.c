#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-i32.val_large_magnitude.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU, 0x4df8c73bU};
_Alignas(16) static const uint32_t in_values[16] = {0x7097c16bU, 0x6d32621bU, 0x4c3209f7U, 0x766387b4U, 0x5392d901U, 0x9c71b55cU, 0xba627123U, 0xb829552aU, 0xa9418691U, 0x8793d396U, 0x66c160a4U, 0xb8cb91e2U, 0x5ccc89d4U, 0x8827812dU, 0x632d4861U, 0x4697ffc0U};
_Alignas(16) static const uint32_t in_indices[16] = {0xe92b8cf4U, 0x0f31485bU, 0x94622444U, 0x32709df5U, 0x004cbef0U, 0x643a3c29U, 0x80f3a1b9U, 0x6da3d430U, 0x11e5b0c0U, 0x5e660aa8U, 0x16af8c13U, 0x2a52e6c0U, 0xef1f9883U, 0xb10083e5U, 0x3b9d1894U, 0x69bc4906U};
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
