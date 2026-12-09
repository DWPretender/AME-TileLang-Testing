#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_near_zero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U, 0x7c3de419U};
_Alignas(16) static const uint32_t in_values[16] = {0x00000001U, 0x00000003U, 0x00000000U, 0x00000002U, 0x00000001U, 0x00000000U, 0x00000000U, 0x00000002U, 0x00000002U, 0x00000002U, 0x00000001U, 0x00000002U, 0x00000002U, 0x00000001U, 0x00000002U, 0x00000003U};
_Alignas(16) static const uint32_t in_indices[16] = {0xc39bd481U, 0xeec4f08aU, 0x3f27bdc2U, 0xcfd71a6fU, 0x90171cecU, 0xafbb62c0U, 0x66a6fef3U, 0x5c042a5fU, 0xdee8887aU, 0x0c488164U, 0x6baec41bU, 0x1fa6774eU, 0xa3328666U, 0xc7f571b1U, 0x5ece89d6U, 0xb9aaab01U};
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
