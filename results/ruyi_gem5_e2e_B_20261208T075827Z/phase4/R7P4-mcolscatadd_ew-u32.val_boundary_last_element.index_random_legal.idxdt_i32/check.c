#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-u32.val_boundary_last_element.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU, 0xc67c4dbdU};
_Alignas(16) static const uint32_t in_values[16] = {0x000000f8U, 0x000000f8U, 0x000000f8U, 0xffffffffU, 0x000000f8U, 0x000000f8U, 0x000000f8U, 0xffffffffU, 0x000000f8U, 0x000000f8U, 0x000000f8U, 0xffffffffU, 0x000000f8U, 0x000000f8U, 0x000000f8U, 0xffffffffU};
_Alignas(16) static const uint32_t in_indices[16] = {0x5ea20378U, 0x0288eecbU, 0x1d62d3dfU, 0x9a43790fU, 0x646a243dU, 0x90bf0fb3U, 0x2f53f1e7U, 0x6bf12241U, 0x7ea08d65U, 0x6dbe9fc7U, 0x3ae5aa41U, 0xde1f89b9U, 0xb3a5428aU, 0x03114bcdU, 0xa1f563c8U, 0xb4dacaa1U};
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
