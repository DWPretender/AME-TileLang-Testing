#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_dense_nonzero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU, 0x83ea70dbU};
_Alignas(16) static const uint32_t in_values[16] = {0x822db70cU, 0x1f881dc7U, 0xdd933996U, 0xf70815d3U, 0x7d452b2dU, 0x171efb89U, 0x394354d7U, 0x45b9c608U, 0x0eca7bb6U, 0xbb682d94U, 0x6a43796dU, 0xd2ea1298U, 0x0ada89edU, 0x215bcae1U, 0x332a6da6U, 0xcee29c72U};
_Alignas(16) static const uint32_t in_indices[16] = {0x75ef8977U, 0x29978d03U, 0x022c8fadU, 0xa682a528U, 0x21eecd8fU, 0x6f1b0428U, 0x516b951eU, 0xa99cdbc2U, 0xd4804fecU, 0x2304b813U, 0xc9afe8b2U, 0x8e6bb15dU, 0x4e944654U, 0x94f5d7deU, 0x8a24deabU, 0xc457ad44U};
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
