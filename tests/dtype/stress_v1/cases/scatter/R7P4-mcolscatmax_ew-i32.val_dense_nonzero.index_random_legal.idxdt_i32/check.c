#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_dense_nonzero.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU, 0x79062c2eU};
_Alignas(16) static const uint32_t in_values[16] = {0x24c7dc87U, 0xe99bc3b8U, 0xc21daae6U, 0x574668f5U, 0x4c23601dU, 0x85f21028U, 0x1939948dU, 0x49afb1f0U, 0xd203f324U, 0x73e68379U, 0x3ce85ddfU, 0x6090cdd9U, 0xe1f3788cU, 0xfd851a4fU, 0xe85fc732U, 0x47974538U};
_Alignas(16) static const uint32_t in_indices[16] = {0x6f584f65U, 0x77a6edefU, 0xf555073fU, 0xb7015987U, 0x8a3d9027U, 0x51d403afU, 0xa7ac22d3U, 0xa0d6cef2U, 0xe96b8735U, 0x29d515acU, 0x04cd169eU, 0xcc3c5c19U, 0x9a9a223dU, 0x3d72c961U, 0xbafef60bU, 0xf8aefcbeU};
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
