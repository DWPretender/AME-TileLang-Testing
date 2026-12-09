#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_near_overflow.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U, 0x63b32f49U};
_Alignas(16) static const uint32_t in_values[16] = {0x7ffffffdU, 0x7ffffffdU, 0x80000001U, 0x80000002U, 0x80000001U, 0x7ffffffdU, 0x7fffffffU, 0x7ffffffeU, 0x80000001U, 0x7fffffffU, 0x7ffffffdU, 0x80000000U, 0x7ffffffdU, 0x7ffffffdU, 0x80000001U, 0x80000000U};
_Alignas(16) static const uint32_t in_indices[16] = {0xc3b49cf7U, 0x0a4048fbU, 0x3d1e0042U, 0x21a34cf0U, 0x800c28cdU, 0x0c3a5619U, 0xa901ecf3U, 0x874fe7e2U, 0xbe24af45U, 0x083195efU, 0xe87af14dU, 0x37e1abc6U, 0x08a7af48U, 0xb9f713dfU, 0xcf8fb8b5U, 0x7ac9569fU};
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
