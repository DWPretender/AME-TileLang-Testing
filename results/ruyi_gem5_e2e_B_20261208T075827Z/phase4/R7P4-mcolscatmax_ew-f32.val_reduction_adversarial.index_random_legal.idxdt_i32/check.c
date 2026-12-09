#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-f32.val_reduction_adversarial.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U, 0x3f000000U};
_Alignas(16) static const uint32_t in_values[16] = {0x4b800000U, 0x3f800000U, 0x3f800000U, 0xcb800000U, 0x3f800000U, 0x3f800000U, 0xcb800000U, 0x4b800000U, 0x3f800000U, 0xcb800000U, 0x4b800000U, 0x3f800000U, 0xcb800000U, 0x4b800000U, 0x3f800000U, 0x3f800000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x6b6e9724U, 0x81b5fb61U, 0xb8b023c9U, 0x0f6ecf44U, 0xa174da91U, 0xf83d192aU, 0x351d9e36U, 0x5c6c189fU, 0x81b9ea72U, 0x722a0e24U, 0xa1d94b93U, 0x29990940U, 0x3b07b6abU, 0x68c08394U, 0x72742675U, 0x6af9b36dU};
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
