#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-mrowscatmax_ew-i32.random0";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x00000002U, 0x00000002U, 0x00000006U, 0x00000005U, 0x00000001U, 0xfffffffdU, 0x00000002U, 0x00000002U, 0xfffffffbU, 0xfffffffeU, 0x00000006U, 0xfffffff9U, 0xffffffffU, 0xfffffffaU, 0x00000008U, 0xfffffffeU};
_Alignas(16) static const uint32_t in_values[16] = {0xfffffff9U, 0xfffffffeU, 0xfffffffcU, 0x00000002U, 0xfffffffbU, 0x00000005U, 0x00000002U, 0x00000003U, 0xfffffffdU, 0xffffffffU, 0xfffffffdU, 0x00000000U, 0x00000004U, 0x00000001U, 0xfffffffbU, 0x00000002U};
_Alignas(16) static const uint32_t in_indices[16] = {0xa2a39dc5U, 0x874c21f4U, 0x345059f7U, 0xcaf0ea6dU, 0xd796a7f3U, 0x109f07d8U, 0x38d289e3U, 0xadc55a15U, 0xe0a03999U, 0x7f51b03aU, 0x305432f4U, 0xe7c84349U, 0x212a04dfU, 0xe59e248aU, 0x13c0185cU, 0xd9efc881U};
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
