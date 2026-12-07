#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_boundary_last_element.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U, 0xeed5c950U};
_Alignas(16) static const uint32_t in_values[16] = {0x0000037cU, 0x0000037cU, 0x0000037cU, 0xffffffffU, 0x0000037cU, 0x0000037cU, 0x0000037cU, 0xffffffffU, 0x0000037cU, 0x0000037cU, 0x0000037cU, 0xffffffffU, 0x0000037cU, 0x0000037cU, 0x0000037cU, 0xffffffffU};
_Alignas(16) static const uint32_t in_indices[16] = {0x1f3baa60U, 0xdfbf9feeU, 0x0253eda7U, 0x42cea662U, 0xab71e860U, 0xc12d8d22U, 0x4b61abaaU, 0x6db09c21U, 0x23b8785eU, 0x9165df55U, 0x6eb68e3aU, 0x1bf9a1e7U, 0xc6e94e8aU, 0x202d7796U, 0x6cc6d9c3U, 0x1f52238eU};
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
