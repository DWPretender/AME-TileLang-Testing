#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_all_positive.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U, 0x625ba4d8U};
_Alignas(16) static const uint32_t in_values[16] = {0x004fd663U, 0xfee8b54dU, 0x719396e0U, 0x036aa4bdU, 0xb3930269U, 0x36a13da1U, 0x47316320U, 0x2d768143U, 0xe31ee096U, 0x413ef9e7U, 0xbfc8b33dU, 0x7d525673U, 0xa86f7241U, 0xaa0a68d7U, 0x12233534U, 0x4fbbdf0bU};
_Alignas(16) static const uint32_t in_indices[16] = {0x918afeb7U, 0x222439beU, 0x979e3a89U, 0xb88c9be3U, 0xda0f366aU, 0x94a9aed1U, 0x3d23063eU, 0xa6e5bbf4U, 0x8bbd767bU, 0xc5050949U, 0x2fde32ebU, 0x35b0c7e6U, 0xebdbbff8U, 0x368f4cc2U, 0xd9096cabU, 0x4a27b80dU};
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
