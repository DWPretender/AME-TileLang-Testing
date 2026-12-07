#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_boundary_first_element.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U, 0x566cb6e2U};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x0000032cU, 0x0000032cU, 0x0000032cU, 0xffffffffU, 0x0000032cU, 0x0000032cU, 0x0000032cU, 0xffffffffU, 0x0000032cU, 0x0000032cU, 0x0000032cU, 0xffffffffU, 0x0000032cU, 0x0000032cU, 0x0000032cU};
_Alignas(16) static const uint32_t in_indices[16] = {0x64826bd7U, 0xbf9a6277U, 0x629f6a73U, 0x45f6e7f7U, 0xee856155U, 0x28b794aeU, 0x743c7334U, 0x76683c74U, 0x65ea4f51U, 0x9e26bf07U, 0x58d8c7ecU, 0x6bc292a3U, 0xa9a4dd7dU, 0x4cb90ae4U, 0x2aac1bc7U, 0x9cb77f58U};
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
