#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_dense_nonzero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U, 0xc6e84874U};
_Alignas(16) static const uint32_t in_values[16] = {0x4a2dbcd9U, 0x4c6047e4U, 0x4839eb40U, 0x83e03796U, 0xb19ebfe5U, 0x9b25d7e5U, 0x505a636bU, 0xccdddbaaU, 0x7702fa4eU, 0x864a9d25U, 0xddfe26dbU, 0x508dc274U, 0x25b08544U, 0x1d49b4baU, 0xb6ac7ae1U, 0x62b90f31U};
_Alignas(16) static const uint32_t in_indices[16] = {0xe0748b03U, 0x77a023cdU, 0x21462a1aU, 0xcb4a8c4aU, 0x9d846971U, 0x407c602eU, 0x6501dfacU, 0xadc4d084U, 0xc3f0678eU, 0x9dd772c1U, 0xaf26aab2U, 0xd9ff9b54U, 0x0949cbc9U, 0xbd4386f7U, 0x3f260b14U, 0xcbb7c290U};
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
