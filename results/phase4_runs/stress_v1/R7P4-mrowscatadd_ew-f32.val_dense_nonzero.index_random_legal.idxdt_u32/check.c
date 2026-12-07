#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-f32.val_dense_nonzero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U};
_Alignas(16) static const uint32_t in_values[16] = {0x5cd75535U, 0xf7ad1f9fU, 0x052e9fc4U, 0x59cf4f42U, 0x30ed51b0U, 0x6adcf792U, 0x34efaba7U, 0x39db4d24U, 0xf4a8ca97U, 0x4f8b9ca2U, 0xc305fc1eU, 0x84800c3eU, 0x041e31edU, 0xd7dc45edU, 0x5d2ece5aU, 0x59451442U};
_Alignas(16) static const uint32_t in_indices[16] = {0x67ec013bU, 0x4dd4a707U, 0xd69e1e64U, 0xedc8288eU, 0x57d1a88eU, 0xe6a2101aU, 0x591a536aU, 0x267224f3U, 0x0788f5e9U, 0xad656873U, 0x780e1be9U, 0x1b05067dU, 0x2d356d2eU, 0x48563aa8U, 0xd5414956U, 0x83ac90e5U};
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
