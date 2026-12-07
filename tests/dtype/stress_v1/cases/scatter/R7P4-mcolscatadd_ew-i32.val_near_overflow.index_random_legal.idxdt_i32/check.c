#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-i32.val_near_overflow.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U, 0x2f2455b7U};
_Alignas(16) static const uint32_t in_values[16] = {0x7ffffffdU, 0x7fffffffU, 0x7ffffffeU, 0x7fffffffU, 0x7fffffffU, 0x7fffffffU, 0x80000000U, 0x80000002U, 0x80000001U, 0x80000002U, 0x80000001U, 0x80000000U, 0x80000001U, 0x80000000U, 0x7ffffffeU, 0x7ffffffdU};
_Alignas(16) static const uint32_t in_indices[16] = {0xe6b9ec92U, 0x5f2536e2U, 0x6ba25afbU, 0x6f814019U, 0x800a94a8U, 0x8fb3834cU, 0x6bb0b176U, 0xb470f71aU, 0x11a16d40U, 0x8927034aU, 0x0420e8e4U, 0x5d5eefd1U, 0x67218998U, 0xe1d3bd6bU, 0x7316be87U, 0xa5a9787dU};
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
