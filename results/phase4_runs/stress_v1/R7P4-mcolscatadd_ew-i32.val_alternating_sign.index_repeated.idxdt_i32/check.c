#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-i32.val_alternating_sign.index_repeated.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU, 0x2933781eU};
_Alignas(16) static const uint32_t in_values[16] = {0x241c2e29U, 0xe8955e2eU, 0x6642cc34U, 0xcc7e3d52U, 0x38a68af5U, 0xe7022e80U, 0x1c4ffe74U, 0xbb942f96U, 0x277c540dU, 0x8dc2ea97U, 0x181de131U, 0xfd1f22efU, 0x5f2be2a5U, 0xc73a6204U, 0x05d08c7aU, 0xb44b35b5U};
_Alignas(16) static const uint32_t in_indices[16] = {0x00000003U, 0x00000001U, 0x00000003U, 0x00000001U, 0x00000003U, 0x00000001U, 0x00000003U, 0x00000001U, 0x00000002U, 0x00000001U, 0x00000001U, 0x00000002U, 0x00000003U, 0x00000000U, 0x00000003U, 0x00000000U};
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
