#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_all_positive.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U, 0x1c2b8285U};
_Alignas(16) static const uint32_t in_values[16] = {0x67145dbfU, 0x49c8b11dU, 0x73fef203U, 0x40b09291U, 0x00553ca0U, 0x45bb18a0U, 0x548cddbeU, 0x65d87df4U, 0x0691af6fU, 0x730dbcf1U, 0x0a58b2afU, 0x7711c47cU, 0x35f8aa1eU, 0x4ff8d835U, 0x06fadba5U, 0x651c87beU};
_Alignas(16) static const uint32_t in_indices[16] = {0x0b3d3fa0U, 0x1c8a20b0U, 0x47465755U, 0xbf0cbe22U, 0xbaafd2b8U, 0x5dd3543bU, 0x69ed4c23U, 0xcefd76aeU, 0x2cac870dU, 0xc5b4698eU, 0xfebe1078U, 0x1a789fdcU, 0x218398c9U, 0x02503fb8U, 0x19c60e51U, 0x4ece66f8U};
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
