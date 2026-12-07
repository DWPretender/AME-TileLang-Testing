#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_all_positive.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U, 0x4905c3b2U};
_Alignas(16) static const uint32_t in_values[16] = {0x04eb65f6U, 0x6baa73f1U, 0x64c49408U, 0x31df5ca5U, 0x0e76493eU, 0x1b0898deU, 0x51ca81b3U, 0x11bcf0a7U, 0x65f71534U, 0x5e0c9793U, 0x2abda28aU, 0x265b75b0U, 0x7e163302U, 0x639c9ef2U, 0x30a8a12aU, 0x607f0adeU};
_Alignas(16) static const uint32_t in_indices[16] = {0x110a092cU, 0x342fd97aU, 0xdf65359aU, 0x7536a55fU, 0x35ff2eb1U, 0xf7f1a930U, 0xed44a16fU, 0x08facadfU, 0x44c2e73fU, 0x6c13cda4U, 0x48e3eb41U, 0xed1972d3U, 0x3defe045U, 0x71a92dacU, 0x812f99c8U, 0x7e59d2ebU};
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
