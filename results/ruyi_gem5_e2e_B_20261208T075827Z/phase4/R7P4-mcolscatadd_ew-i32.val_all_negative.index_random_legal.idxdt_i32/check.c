#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-i32.val_all_negative.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU, 0x610f761cU};
_Alignas(16) static const uint32_t in_values[16] = {0xaa4c03a2U, 0x98b69216U, 0xaabd1cd6U, 0xb6156f3cU, 0x9938b261U, 0xd93c1999U, 0xfdc443d8U, 0xbf7d0c0dU, 0xc33268d0U, 0x9738d44aU, 0x8eb1724bU, 0xde534e02U, 0xa62d6884U, 0xd85d1facU, 0x993e41f4U, 0xac711b3cU};
_Alignas(16) static const uint32_t in_indices[16] = {0x0e565f19U, 0xc1ebb3d7U, 0xd3e4d3e9U, 0x3cdbda6cU, 0xa79f1887U, 0x6caadbe6U, 0x1d5733f5U, 0x35903380U, 0xd3bff444U, 0x733950ecU, 0xc40be70fU, 0x2b9f514aU, 0x13709ed1U, 0x428686a1U, 0x2012dbbeU, 0xc64045b4U};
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
