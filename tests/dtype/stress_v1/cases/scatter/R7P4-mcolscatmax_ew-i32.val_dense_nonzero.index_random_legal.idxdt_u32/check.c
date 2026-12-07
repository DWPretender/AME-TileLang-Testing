#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_dense_nonzero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U, 0x1a6810b8U};
_Alignas(16) static const uint32_t in_values[16] = {0x0ccd43e6U, 0x614062f3U, 0x20a235fdU, 0xff071285U, 0x263eafdbU, 0xc0d0cf7dU, 0x06a4776eU, 0xcd7496e6U, 0x393c739aU, 0x398e521eU, 0x19c55f76U, 0x9e03830dU, 0x1b15cf4fU, 0x47716110U, 0x473aaab8U, 0x5ae7491eU};
_Alignas(16) static const uint32_t in_indices[16] = {0x228d1e1dU, 0x81463c03U, 0x59bbb978U, 0x3da63798U, 0x0743465fU, 0x5255468bU, 0x93a01eb3U, 0xcd77598aU, 0x39064837U, 0x1b494fbfU, 0xf5986910U, 0xa8a5c256U, 0xbbfd7fa9U, 0x28162c62U, 0x08eaa5f1U, 0x4efc3e7dU};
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
