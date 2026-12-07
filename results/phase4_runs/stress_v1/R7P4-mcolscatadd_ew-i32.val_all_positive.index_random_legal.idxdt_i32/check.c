#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-i32.val_all_positive.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU, 0x7036804fU};
_Alignas(16) static const uint32_t in_values[16] = {0x6e60d540U, 0x7ba40d74U, 0x7de4bb48U, 0x7321966dU, 0x22a20468U, 0x00aa5d38U, 0x643c8d11U, 0x12fd47f7U, 0x492e42fbU, 0x3bb9ef06U, 0x5f987267U, 0x6860e2c6U, 0x1e3165e0U, 0x4b394ab5U, 0x40b86a36U, 0x6ef6f6f6U};
_Alignas(16) static const uint32_t in_indices[16] = {0xc363e199U, 0x82630880U, 0x2b39b149U, 0xc8e0452cU, 0xf4db9cc9U, 0x65a360a4U, 0xb82ed5f7U, 0x7724e06dU, 0xd07ad6e1U, 0x98f8ae45U, 0xc5b49961U, 0x2f01b5fbU, 0x6ed171c6U, 0xd738dd5aU, 0x78ced97aU, 0x1d354730U};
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
