#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-i32.val_alternating_sign.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U, 0x59536824U};
_Alignas(16) static const uint32_t in_values[16] = {0x120de0d7U, 0xf442333dU, 0x716da19fU, 0xdea721a3U, 0x5446a4d2U, 0xdecb7ab1U, 0x3ebeb0ccU, 0xd85a8393U, 0x5b123612U, 0x92668ba8U, 0x35534d65U, 0x8718bcdeU, 0x53a8b353U, 0x8c40b46cU, 0x44f29b18U, 0xd48c1f8eU};
_Alignas(16) static const uint32_t in_indices[16] = {0xcba7c242U, 0xa4ea8fb8U, 0x61264494U, 0x3fa57ff5U, 0x3f43f7a5U, 0xbf7d8c24U, 0x0c55b372U, 0x16f3e86eU, 0x145d4379U, 0xb6ad9cd4U, 0xfc88889dU, 0xdaf407feU, 0xb2b4ff3dU, 0x26eaa12bU, 0xb3b82c49U, 0xc8f76f00U};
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
