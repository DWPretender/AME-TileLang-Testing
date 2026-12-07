#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_large_magnitude.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U, 0x75381006U};
_Alignas(16) static const uint32_t in_values[16] = {0x81e85719U, 0xc24efc88U, 0x9c5cfd82U, 0x9d99917dU, 0x8a28fa5aU, 0xd0f1fcc1U, 0x954d51cdU, 0x986a08eaU, 0x9f5b83ddU, 0xcbff3435U, 0x871da414U, 0xd97f207eU, 0xfe3a2f7eU, 0xc8bc88c8U, 0xa0e3ee80U, 0xbe5d5674U};
_Alignas(16) static const uint32_t in_indices[16] = {0x94297178U, 0x0c47a091U, 0x170ddf9dU, 0xe1795335U, 0xb7e02b4fU, 0x5937378bU, 0xc427723dU, 0x6e2418e5U, 0xdb0fbffcU, 0x0353bbe0U, 0x2541e4fbU, 0x49834f37U, 0x5a4c85c4U, 0x2992a179U, 0x2dc4f0efU, 0xde735b5cU};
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
