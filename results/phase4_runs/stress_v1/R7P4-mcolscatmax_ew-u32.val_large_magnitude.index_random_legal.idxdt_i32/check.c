#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_large_magnitude.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU, 0x66b2781dU};
_Alignas(16) static const uint32_t in_values[16] = {0xb9537c4eU, 0xcb3026d7U, 0xc7ab92abU, 0xf058249dU, 0xc3a3660fU, 0xe38012b4U, 0x9e634d33U, 0xe69dceb5U, 0x9184829fU, 0xce2294c5U, 0xc40b2180U, 0xf06923beU, 0xf56bb0bfU, 0xcaa7fe56U, 0xfab12929U, 0xa874d18bU};
_Alignas(16) static const uint32_t in_indices[16] = {0x907cef85U, 0xa1e5bc08U, 0xa0b30642U, 0xb41f6d6fU, 0x164cf759U, 0x6496f077U, 0x49551b49U, 0xafd03739U, 0xa956e4dbU, 0x775e5252U, 0x0bf22104U, 0xc10fd68cU, 0x120374ccU, 0x5035405fU, 0xaa9ac88cU, 0x3f57b8fcU};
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
