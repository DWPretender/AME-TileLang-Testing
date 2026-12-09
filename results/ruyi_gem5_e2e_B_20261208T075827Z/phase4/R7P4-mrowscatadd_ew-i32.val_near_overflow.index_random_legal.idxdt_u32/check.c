#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_near_overflow.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU, 0x0ad5f93cU};
_Alignas(16) static const uint32_t in_values[16] = {0x80000001U, 0x7fffffffU, 0x7fffffffU, 0x80000000U, 0x7ffffffeU, 0x7ffffffdU, 0x7ffffffeU, 0x7fffffffU, 0x80000000U, 0x80000000U, 0x80000000U, 0x7ffffffeU, 0x7ffffffdU, 0x80000000U, 0x80000002U, 0x80000001U};
_Alignas(16) static const uint32_t in_indices[16] = {0x11bf15b6U, 0x166615a0U, 0xdc2654aaU, 0xe3be9858U, 0xb1da9121U, 0x5413b95bU, 0x9af5600cU, 0x2866e9c9U, 0x015028d9U, 0xa0042710U, 0x42b9a1c9U, 0x1ec6f56dU, 0x469d3bd0U, 0xf2c091adU, 0x745046e2U, 0xfa48614bU};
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
