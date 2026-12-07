#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-f32.val_dense_nonzero.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U, 0xc0a00000U};
_Alignas(16) static const uint32_t in_values[16] = {0xa3704003U, 0xb1683f05U, 0x0e7c611dU, 0xc5a890bfU, 0x15ada224U, 0x02c9d4b0U, 0x9f0713d4U, 0xb2665367U, 0x6066e16aU, 0x6711352bU, 0x5179165cU, 0xa077f289U, 0x36fae960U, 0xe536c388U, 0x7e8a3058U, 0xa63f7397U};
_Alignas(16) static const uint32_t in_indices[16] = {0x2c8d8903U, 0x96f5b4ecU, 0x31315ecbU, 0x4437dc83U, 0x47e0b0d8U, 0xb169eb4bU, 0xf3ad9652U, 0xb727bad1U, 0xf5f4c4e8U, 0xc521ad65U, 0xa7162fabU, 0x9d41b346U, 0x24488a32U, 0x41ef4b24U, 0xec05723eU, 0x390dae2dU};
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
