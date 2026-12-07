#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_dense_nonzero.index_repeated.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU, 0x342bd8ebU};
_Alignas(16) static const uint32_t in_values[16] = {0x503a3d2fU, 0x3961ab16U, 0xea442ef2U, 0xdb9908a1U, 0x923cb7afU, 0xa35c528cU, 0xd8e04ae1U, 0x1d921d72U, 0x9b37dcc0U, 0x7b5d1d50U, 0x9760a6dcU, 0x1fd9d67fU, 0xbb8663a9U, 0x21ec0a33U, 0xca59a399U, 0x1db0aadfU};
_Alignas(16) static const uint32_t in_indices[16] = {0x00000003U, 0x00000002U, 0x00000002U, 0x00000003U, 0x00000000U, 0x00000000U, 0x00000003U, 0x00000003U, 0x00000002U, 0x00000000U, 0x00000000U, 0x00000002U, 0x00000002U, 0x00000002U, 0x00000001U, 0x00000001U};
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
