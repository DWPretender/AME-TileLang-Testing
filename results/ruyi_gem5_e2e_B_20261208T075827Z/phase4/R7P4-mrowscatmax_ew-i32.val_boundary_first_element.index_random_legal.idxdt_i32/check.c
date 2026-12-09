#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_boundary_first_element.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU, 0x7aef760bU};
_Alignas(16) static const uint32_t in_values[16] = {0x7fffffffU, 0x0000022fU, 0x0000022fU, 0x0000022fU, 0x7fffffffU, 0x0000022fU, 0x0000022fU, 0x0000022fU, 0x7fffffffU, 0x0000022fU, 0x0000022fU, 0x0000022fU, 0x7fffffffU, 0x0000022fU, 0x0000022fU, 0x0000022fU};
_Alignas(16) static const uint32_t in_indices[16] = {0xed763b24U, 0x9cb978cbU, 0x04ed6029U, 0x71dcdc51U, 0x3fd9978cU, 0x3fb56b88U, 0xdef9ffdbU, 0x0504efbfU, 0xea3b0856U, 0x3c0bfb93U, 0x291ddaafU, 0x44af25a6U, 0x931c58a3U, 0x143cdcabU, 0x268aa35aU, 0x4ad06cdcU};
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
    probe_mrowscatmax_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
