#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-u32.val_boundary_first_element.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U, 0xb9793db6U};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x00000175U, 0x00000175U, 0x00000175U, 0xffffffffU, 0x00000175U, 0x00000175U, 0x00000175U, 0xffffffffU, 0x00000175U, 0x00000175U, 0x00000175U, 0xffffffffU, 0x00000175U, 0x00000175U, 0x00000175U};
_Alignas(16) static const uint32_t in_indices[16] = {0x10a82caaU, 0x6d1f4cb9U, 0xef31b8cdU, 0x0844048eU, 0xb7d7c48fU, 0xd061453dU, 0x6cf0dd01U, 0xd2b804cfU, 0xd682182aU, 0x4728c62aU, 0x8ddc0e70U, 0x5819540fU, 0xb1a64657U, 0xc8c1bd10U, 0xfad685cbU, 0x3ed2d493U};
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
