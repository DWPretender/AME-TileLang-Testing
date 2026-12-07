#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_all_positive.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU, 0x3b7e418bU};
_Alignas(16) static const uint32_t in_values[16] = {0xc02bb85fU, 0x15f9c0e7U, 0x9c36ad95U, 0x7c0982e9U, 0xf549e73aU, 0x0d9072d8U, 0x60d64df6U, 0xeba8133bU, 0xe73ada4fU, 0x40d8b23eU, 0x33a83edbU, 0xc42defd8U, 0x658972b4U, 0xf2daf773U, 0x9eb8d56aU, 0x89fed2e8U};
_Alignas(16) static const uint32_t in_indices[16] = {0x455992c3U, 0x2c4abb54U, 0xbc9bbcb3U, 0xe14a23d1U, 0xb91cd25dU, 0x41b16a52U, 0xb59e9c10U, 0x51cb515fU, 0x15929abbU, 0x29dc217cU, 0x0df985e2U, 0x9042733aU, 0x878a3761U, 0x4288cfe2U, 0x206b0d95U, 0x5bf9a9abU};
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
