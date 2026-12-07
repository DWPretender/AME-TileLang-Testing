#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-f32.val_large_magnitude.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U};
_Alignas(16) static const uint32_t in_values[16] = {0xff000000U, 0x7f000000U, 0x7e800000U, 0xff000000U, 0xfe800000U, 0xfe800000U, 0x7e800000U, 0xfe800000U, 0x7f000000U, 0xff000000U, 0x7f000000U, 0x7e800000U, 0xfe800000U, 0xff000000U, 0x7f000000U, 0xff000000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x55b9d6ccU, 0x9394b0edU, 0xbd4be439U, 0xdbd2edd3U, 0xd306bafbU, 0xedb3301dU, 0x428cf55dU, 0x04f5ae81U, 0xdb956693U, 0x81da0465U, 0xb095ab86U, 0x2cac1a36U, 0x8f10535cU, 0xc8b46392U, 0x588d7457U, 0x834aeabeU};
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
    probe_mcolscatmax_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
