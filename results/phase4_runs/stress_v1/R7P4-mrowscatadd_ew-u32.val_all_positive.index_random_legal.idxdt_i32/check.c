#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-u32.val_all_positive.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U, 0x8a8fd8b6U};
_Alignas(16) static const uint32_t in_values[16] = {0x712b65d7U, 0x0e6cde01U, 0x02157472U, 0xed651434U, 0xed684882U, 0x5e2ccdd2U, 0xc9a3505bU, 0xb872c7e0U, 0xa9d4f23aU, 0x84a76d14U, 0x6e40ba91U, 0xce7cf807U, 0xc94a36c3U, 0x122da4f7U, 0x9ad99912U, 0xedc40db2U};
_Alignas(16) static const uint32_t in_indices[16] = {0x6ddd057fU, 0xee3deea1U, 0xb09d0543U, 0xf7befbc7U, 0x2738d19eU, 0xe9457ce9U, 0x3c49e415U, 0x77e6f1c0U, 0xc5d68e7bU, 0xdaf4e0e2U, 0x769aeb43U, 0xa0d139d9U, 0x8f4a82e4U, 0x8d7296adU, 0x42489785U, 0x9ac5fa2bU};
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
    probe_mrowscatadd_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
