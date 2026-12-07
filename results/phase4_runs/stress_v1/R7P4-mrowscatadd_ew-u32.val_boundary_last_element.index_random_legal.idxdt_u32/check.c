#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-u32.val_boundary_last_element.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U, 0x67d1cba7U};
_Alignas(16) static const uint32_t in_values[16] = {0x000002cbU, 0x000002cbU, 0x000002cbU, 0xffffffffU, 0x000002cbU, 0x000002cbU, 0x000002cbU, 0xffffffffU, 0x000002cbU, 0x000002cbU, 0x000002cbU, 0xffffffffU, 0x000002cbU, 0x000002cbU, 0x000002cbU, 0xffffffffU};
_Alignas(16) static const uint32_t in_indices[16] = {0x0f3127b5U, 0x1fb54869U, 0xa8d862cfU, 0x3ab1d0e7U, 0x7c2eb29dU, 0xa0381d0eU, 0x48e59895U, 0x09006ed8U, 0x4fd5dc8cU, 0x26946ce0U, 0x99873691U, 0x88843d3fU, 0xbb1e45b5U, 0x5f91b55dU, 0x3d0aee2eU, 0xed633568U};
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
    probe_mrowscatadd_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
