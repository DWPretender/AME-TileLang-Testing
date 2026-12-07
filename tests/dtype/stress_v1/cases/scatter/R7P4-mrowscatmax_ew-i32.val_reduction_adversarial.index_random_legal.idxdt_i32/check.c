#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_reduction_adversarial.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU, 0x57641c1eU};
_Alignas(16) static const uint32_t in_values[16] = {0x7fffffffU, 0x00000001U, 0x00000001U, 0x80000000U, 0x00000001U, 0x00000001U, 0x80000000U, 0x7fffffffU, 0x00000001U, 0x80000000U, 0x7fffffffU, 0x00000001U, 0x80000000U, 0x7fffffffU, 0x00000001U, 0x00000001U};
_Alignas(16) static const uint32_t in_indices[16] = {0x357d5982U, 0x1a3538c0U, 0x778c31fcU, 0xd651d23eU, 0x017ee944U, 0x5767e8e6U, 0xaaee284fU, 0xc6775f75U, 0x563aad9cU, 0xd5de529aU, 0xc0fa6428U, 0x863ba3c3U, 0xc8e4a375U, 0xba47eecfU, 0x9bfe816cU, 0x5a312eb3U};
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
