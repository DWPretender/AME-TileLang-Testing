#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_alternating_sign.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U, 0x011fe1a3U};
_Alignas(16) static const uint32_t in_values[16] = {0x61c7800bU, 0xa9c332e6U, 0x544896cdU, 0x9aac50ebU, 0x1811521fU, 0x991f16bcU, 0x7d61c1c1U, 0x9cf01e7aU, 0x14477ae5U, 0xff63dfb0U, 0x6bb4688dU, 0xe7a05bfeU, 0x69ecbb11U, 0xa285f99bU, 0x4d6ff07eU, 0xb18986f1U};
_Alignas(16) static const uint32_t in_indices[16] = {0x20b7b996U, 0x8842038dU, 0xbacba1d6U, 0xbbab1da7U, 0x23e11ea2U, 0x53717712U, 0x4ef1f804U, 0x8b280ae1U, 0x5c0ca960U, 0x8aa35ddcU, 0xc955d817U, 0x75b95bbcU, 0x32406ccfU, 0x0b28be3cU, 0x52c7e723U, 0xc7b577a7U};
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
