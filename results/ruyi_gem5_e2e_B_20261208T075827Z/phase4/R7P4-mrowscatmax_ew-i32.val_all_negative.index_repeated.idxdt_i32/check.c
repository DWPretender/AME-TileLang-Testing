#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_all_negative.index_repeated.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU, 0x4df82aabU};
_Alignas(16) static const uint32_t in_values[16] = {0xecfc3968U, 0x955e9921U, 0xf014b087U, 0xbbfde5e8U, 0x92664061U, 0x85da140eU, 0x860dd511U, 0xfa31e9cbU, 0x8e6522e8U, 0xbd5a6f1fU, 0xa8306b9fU, 0xf8978e18U, 0xb65befe4U, 0xea453488U, 0xdd4ebce2U, 0xdba3f33fU};
_Alignas(16) static const uint32_t in_indices[16] = {0x00000003U, 0x00000001U, 0x00000001U, 0x00000003U, 0x00000001U, 0x00000001U, 0x00000003U, 0x00000003U, 0x00000001U, 0x00000002U, 0x00000002U, 0x00000001U, 0x00000000U, 0x00000000U, 0x00000002U, 0x00000002U};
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
