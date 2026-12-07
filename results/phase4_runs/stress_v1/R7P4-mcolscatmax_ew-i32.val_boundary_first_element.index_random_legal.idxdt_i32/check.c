#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_boundary_first_element.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU, 0x6e6a8c4cU};
_Alignas(16) static const uint32_t in_values[16] = {0x7fffffffU, 0x000001f2U, 0x000001f2U, 0x000001f2U, 0x7fffffffU, 0x000001f2U, 0x000001f2U, 0x000001f2U, 0x7fffffffU, 0x000001f2U, 0x000001f2U, 0x000001f2U, 0x7fffffffU, 0x000001f2U, 0x000001f2U, 0x000001f2U};
_Alignas(16) static const uint32_t in_indices[16] = {0xa2e1e452U, 0x375493ccU, 0xd1863edcU, 0x083a74bfU, 0xe6fa748bU, 0xf74d9456U, 0x4f417f08U, 0x153c75c7U, 0xd06717afU, 0xa9bb07daU, 0x04c3f33bU, 0x588e442cU, 0x5edb7265U, 0xff682875U, 0xc0c3b952U, 0x8c7e9223U};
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
