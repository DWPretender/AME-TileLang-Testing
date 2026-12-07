#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-f32.val_denormals.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U};
_Alignas(16) static const uint32_t in_values[16] = {0x0022fa1dU, 0x8078d49bU, 0x803a8ebeU, 0x002ebc1aU, 0x005f1059U, 0x800f4870U, 0x004ec426U, 0x80454bb8U, 0x8036fef3U, 0x001698e5U, 0x806ec43aU, 0x0039613fU, 0x80562ca9U, 0x807b7295U, 0x8044d367U, 0x807d9a2fU};
_Alignas(16) static const uint32_t in_indices[16] = {0xef2b3fdcU, 0xf4e975b7U, 0x267257bbU, 0x638bd760U, 0xde8d212eU, 0x6ccf82a3U, 0xf42b79e0U, 0x9bfc7ef4U, 0x3fc9b1abU, 0x3e2a71fdU, 0x96072d39U, 0xb245d7ffU, 0x46cc46e2U, 0xe30f5d6fU, 0x3ede70e3U, 0x6a4a7117U};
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
    probe_mcolscatadd_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
