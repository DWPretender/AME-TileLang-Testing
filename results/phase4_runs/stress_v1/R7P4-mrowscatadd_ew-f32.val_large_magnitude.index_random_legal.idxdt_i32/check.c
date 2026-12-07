#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-f32.val_large_magnitude.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0xbf400000U};
_Alignas(16) static const uint32_t in_values[16] = {0x7f000000U, 0x7f000000U, 0xff000000U, 0x7f000000U, 0xff000000U, 0xfe800000U, 0x7f000000U, 0xfe800000U, 0xff000000U, 0xfe800000U, 0x7e800000U, 0xff000000U, 0xff000000U, 0x7e800000U, 0x7f000000U, 0x7e800000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x3a59b0d3U, 0x7dbcba2cU, 0xa312b1a2U, 0x7b1f15faU, 0xec843433U, 0xf99d38cdU, 0x2d6c271aU, 0xdfc124c9U, 0x689b4128U, 0x1f368964U, 0xc1747582U, 0x074a0c34U, 0xf9110f2eU, 0xb50ee904U, 0xa7a22113U, 0x0c4db142U};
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
