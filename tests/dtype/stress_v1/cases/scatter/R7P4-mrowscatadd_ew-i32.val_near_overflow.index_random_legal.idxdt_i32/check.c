#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_near_overflow.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU, 0x3f3b1cbbU};
_Alignas(16) static const uint32_t in_values[16] = {0x80000001U, 0x7ffffffdU, 0x7ffffffeU, 0x80000002U, 0x7ffffffdU, 0x80000002U, 0x7ffffffeU, 0x80000002U, 0x80000000U, 0x7ffffffeU, 0x7ffffffeU, 0x7fffffffU, 0x80000000U, 0x7ffffffdU, 0x80000001U, 0x7ffffffeU};
_Alignas(16) static const uint32_t in_indices[16] = {0x69f3c30fU, 0x6fe0ddc8U, 0xec88f134U, 0x7d79b246U, 0x290a9169U, 0x7288812dU, 0xf0480a31U, 0xd4fc298cU, 0x514d1cfcU, 0x3fad7f1cU, 0xd81a27c6U, 0x173d4d1fU, 0xb2a75231U, 0xaa4b18d9U, 0x3ffd6c18U, 0xb74d3ec9U};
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
