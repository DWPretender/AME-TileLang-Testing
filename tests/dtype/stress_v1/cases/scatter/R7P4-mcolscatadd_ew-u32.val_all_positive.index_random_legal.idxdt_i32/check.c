#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-u32.val_all_positive.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U, 0x9bd31b10U};
_Alignas(16) static const uint32_t in_values[16] = {0x4675f017U, 0xd5ecab61U, 0x13e9e582U, 0x862d16d5U, 0xb014d414U, 0x2220d560U, 0x97e71130U, 0xb6c64ab6U, 0x336aa65dU, 0x203ee069U, 0xc42ac7c2U, 0x50db847dU, 0x68fdd8e9U, 0xe74c8888U, 0x22e6554cU, 0x8ff80b0eU};
_Alignas(16) static const uint32_t in_indices[16] = {0xe9bff56bU, 0x6e6cc45dU, 0x74082c20U, 0x3ba72420U, 0x775f3a15U, 0xddada696U, 0xad947800U, 0x09d843a1U, 0x3bea5a12U, 0x2aee0da0U, 0x7496f390U, 0xc74980c9U, 0xee105504U, 0x0f87cbc8U, 0xb904bad2U, 0xdff7a82eU};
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
