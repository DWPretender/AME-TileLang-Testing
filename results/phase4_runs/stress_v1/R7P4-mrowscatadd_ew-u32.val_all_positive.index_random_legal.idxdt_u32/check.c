#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-u32.val_all_positive.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU, 0x0e688a0bU};
_Alignas(16) static const uint32_t in_values[16] = {0x9a81e188U, 0x89798039U, 0xddc12058U, 0xc8b86a70U, 0xa3d94f7aU, 0x3b0d745eU, 0x639ecf2dU, 0x81d32f8aU, 0xb480a51cU, 0x7ddd8ee3U, 0x77ac27e8U, 0x0593227bU, 0xb3e97e39U, 0x53a0daacU, 0xa86275c3U, 0xbb26a5b5U};
_Alignas(16) static const uint32_t in_indices[16] = {0x97aca9feU, 0xb244b84fU, 0x52599076U, 0x867c95f0U, 0xc33b1751U, 0x53262e0dU, 0x8eb5319eU, 0xe2299bfcU, 0xdd3d524fU, 0xfdf0352cU, 0x96c339e2U, 0xed8d6fa0U, 0x4776c933U, 0x1a0dbb30U, 0xf8ee9b6aU, 0xfb981ad1U};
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
