#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_uniform_constant.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U, 0x0eb4b1e8U};
_Alignas(16) static const uint32_t in_values[16] = {0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U, 0x8480d100U};
_Alignas(16) static const uint32_t in_indices[16] = {0x7ce094cfU, 0xd3ae275aU, 0xb000b49bU, 0xf601f922U, 0x9750d21eU, 0x243f55b6U, 0x9f637df1U, 0xf5bfd962U, 0xfc0fe02cU, 0x90ed19e6U, 0xb8608077U, 0x51e3da55U, 0x4e84b3c1U, 0x619b3720U, 0xe18a54bdU, 0x5772a3bdU};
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
