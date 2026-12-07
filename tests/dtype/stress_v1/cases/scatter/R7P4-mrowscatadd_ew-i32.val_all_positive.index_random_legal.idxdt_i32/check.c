#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_all_positive.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U, 0x2aeb7aa7U};
_Alignas(16) static const uint32_t in_values[16] = {0x6f333d6fU, 0x6e734d00U, 0x35cd2b29U, 0x5cb4b560U, 0x30388931U, 0x6003c8d8U, 0x15c158daU, 0x395101a6U, 0x18cf446dU, 0x3c261604U, 0x24d944c0U, 0x236cb070U, 0x324089ecU, 0x278c4d13U, 0x1836a27cU, 0x4da2e2e0U};
_Alignas(16) static const uint32_t in_indices[16] = {0xfa81e910U, 0x6402872fU, 0x4097cb9eU, 0x9902494dU, 0x6987ef18U, 0x7a3ba6c1U, 0x807fce22U, 0xabb24d8aU, 0x8e16072bU, 0xb49f2f03U, 0x342aef59U, 0x72564660U, 0x82dde253U, 0xf9363a9eU, 0x16127647U, 0xc5890177U};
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
