#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_near_overflow.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U, 0xb0d74721U};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x00000000U, 0x00000002U, 0xffffffffU, 0xfffffffeU, 0xfffffffdU, 0x00000000U, 0x00000000U, 0xfffffffdU, 0x00000002U, 0xffffffffU, 0x00000002U, 0xfffffffeU, 0xffffffffU, 0xfffffffeU, 0xffffffffU};
_Alignas(16) static const uint32_t in_indices[16] = {0x69092a3dU, 0x8bee01adU, 0xdd39f84eU, 0x6531f2daU, 0x9fa56c3eU, 0x20cc2beaU, 0xe54cae97U, 0xe2adb200U, 0x4ca38c4fU, 0x7895011cU, 0x0148b717U, 0x217ca3e5U, 0xb527e59fU, 0x0a2a4f05U, 0xe80eb7e9U, 0xd23c4164U};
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
