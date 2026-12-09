#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_large_magnitude.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU, 0x43271f4aU};
_Alignas(16) static const uint32_t in_values[16] = {0x6afe4602U, 0x717932bbU, 0x931ef3b5U, 0x7a90b35cU, 0x72b7f20aU, 0x8512f3cfU, 0x7e85fd40U, 0x6c8dd987U, 0xaf60692aU, 0xa9fa98ffU, 0x543e6bf7U, 0xafc5c710U, 0x6d8ab40dU, 0x9391d041U, 0x49bb7433U, 0x834040d2U};
_Alignas(16) static const uint32_t in_indices[16] = {0x3c395031U, 0x2d2371ffU, 0xf06d6ae7U, 0xe1d22426U, 0x48477394U, 0x5a301c96U, 0x6140dc40U, 0xdf87d620U, 0x7afdf251U, 0x17143cc0U, 0x2a8bdc17U, 0x1469548dU, 0xff4b2ab0U, 0x0d85e09bU, 0xf5846c6eU, 0x142ebc31U};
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
