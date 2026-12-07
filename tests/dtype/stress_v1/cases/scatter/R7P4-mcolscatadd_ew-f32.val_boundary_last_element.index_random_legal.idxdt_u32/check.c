#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-f32.val_boundary_last_element.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U};
_Alignas(16) static const uint32_t in_values[16] = {0xbf400000U, 0xbf400000U, 0xbf400000U, 0x7f7fffffU, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0x7f7fffffU, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0x7f7fffffU, 0xbf400000U, 0xbf400000U, 0xbf400000U, 0x7f7fffffU};
_Alignas(16) static const uint32_t in_indices[16] = {0xf738446aU, 0x0794e924U, 0xe1ac2dc6U, 0x894ece02U, 0xfb8fbee8U, 0x8d379ac4U, 0x607c192cU, 0x77462997U, 0xe535bf38U, 0xb6bf804bU, 0x0b2ff670U, 0xfcb1a1e8U, 0x3eddcb4aU, 0x225c4392U, 0x482b6917U, 0xac742111U};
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
