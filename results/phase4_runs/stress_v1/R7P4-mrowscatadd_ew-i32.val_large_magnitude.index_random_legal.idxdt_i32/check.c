#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_large_magnitude.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U, 0x60881d88U};
_Alignas(16) static const uint32_t in_values[16] = {0x4223f857U, 0x6c4d9b38U, 0xb89c0107U, 0x5ab2da06U, 0x62cde8e0U, 0xaec6e4b8U, 0x845a33f0U, 0x85fe85a3U, 0xb09c9f68U, 0x8299585dU, 0x5dd333d5U, 0x7f8fbb61U, 0x75a8ba0bU, 0x5eff91e7U, 0x8e46be09U, 0x7308283aU};
_Alignas(16) static const uint32_t in_indices[16] = {0x1afd365eU, 0x8823b3b7U, 0xf04ccea6U, 0x3ff8dee9U, 0x3d4e39c3U, 0xa5bbd724U, 0x0a2c544dU, 0x8fa50ff6U, 0xe7054242U, 0x81935811U, 0x48826f84U, 0x93af4cbdU, 0xfb483e2cU, 0xa29aa692U, 0xf5fb6d40U, 0xf3033ef4U};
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
