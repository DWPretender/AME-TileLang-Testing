#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_dense_nonzero.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU, 0x09600a6aU};
_Alignas(16) static const uint32_t in_values[16] = {0x69ad75f0U, 0x5e113b6cU, 0xb64c7b27U, 0xd05f4128U, 0x707cdd03U, 0xc7ff7da4U, 0xf8637c90U, 0xc7137e9fU, 0xc8a971bbU, 0xb5091458U, 0x80b36cdfU, 0x17d54a74U, 0xa685f1d9U, 0x011c7f06U, 0x0f711639U, 0xad1f9378U};
_Alignas(16) static const uint32_t in_indices[16] = {0x7f92005cU, 0xa2aca229U, 0x9ca4fa6fU, 0xd0c18310U, 0xc3c0944cU, 0x86822067U, 0x0185dee0U, 0x7c7e9b3aU, 0x626c5bcfU, 0xaba7125bU, 0x9a90ea38U, 0x74368042U, 0x5bad868fU, 0x6170883dU, 0x337e3392U, 0x2244327bU};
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
