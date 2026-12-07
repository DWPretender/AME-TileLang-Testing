#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowzip_ew-f32.boundary_last_element__denormals";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowzip_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst0[16] = {0xbf400000U, 0xbf400000U, 0xbf400000U, 0x7f7fffffU, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0x7f7fffffU, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0x7f7fffffU, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0x7f7fffffU};
_Alignas(16) static uint32_t in_dst1[16] = {0x00348c71U, 0x800736deU, 0x804c790aU, 0x007587e5U, 0x80589003U, 0x00334868U, 0x00618511U, 0x007caf3eU, 0x8010ec9dU, 0x803d390bU, 0x80428ee7U, 0x8030e7e0U, 0x006fb36eU, 0x00791a39U, 0x0031eacdU, 0x005092eeU};
_Alignas(16) static uint32_t out0[16] = {0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU};
_Alignas(16) static uint32_t out1[16] = {0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU, 0xCDU};
int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
        return 2;
    }
    fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_mrowzip_ew((uint32_t *)in_dst0, (uint32_t *)in_dst1, out0, out1);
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
    fprintf(stderr, "OUT1=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", out1[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_DST0=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_dst0[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_DST1=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_dst1[i]);
    fprintf(stderr, "\n");
    return 0;
}
