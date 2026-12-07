#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-u32.val_boundary_first_element.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U, 0x76b57474U};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x00000282U, 0x00000282U, 0x00000282U, 0xffffffffU, 0x00000282U, 0x00000282U, 0x00000282U, 0xffffffffU, 0x00000282U, 0x00000282U, 0x00000282U, 0xffffffffU, 0x00000282U, 0x00000282U, 0x00000282U};
_Alignas(16) static const uint32_t in_indices[16] = {0x28f7ec1cU, 0x08680b1dU, 0x8e758356U, 0xac2f3d4aU, 0xe7e47998U, 0xea00e4c5U, 0x637e69e1U, 0xb61a5019U, 0xe0ebea7fU, 0xe1d3e3baU, 0xb482976fU, 0xb34936e8U, 0xc5063c85U, 0x61a63d50U, 0x950413c2U, 0x48d88e7bU};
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
