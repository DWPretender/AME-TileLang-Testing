#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-f32.val_denormals.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U, 0x4cbebc20U};
_Alignas(16) static const uint32_t in_values[16] = {0x802ad4a7U, 0x80402840U, 0x007eb6f6U, 0x001e41a4U, 0x8068b1a2U, 0x004ce65fU, 0x006b6996U, 0x00456986U, 0x80488662U, 0x00238381U, 0x807fce3fU, 0x0020d43eU, 0x8049ae56U, 0x803fb4daU, 0x0023369dU, 0x007e34e5U};
_Alignas(16) static const uint32_t in_indices[16] = {0xea695f89U, 0xfd83b774U, 0x3eaa0639U, 0x1f925edeU, 0x9edbf3bcU, 0x45eff187U, 0xc0e11afaU, 0xbe4c516dU, 0xf864d514U, 0x01e974cfU, 0x86137d2fU, 0xef04a50cU, 0xca986e27U, 0x35fd544dU, 0x76609a1cU, 0x128b5ad1U};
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
