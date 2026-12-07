#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_large_magnitude.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U, 0x7cae5460U};
_Alignas(16) static const uint32_t in_values[16] = {0x633c7345U, 0x432c5adfU, 0x9852b4ceU, 0xa9fbe978U, 0x7fbcd00eU, 0x5985cf41U, 0x5020685dU, 0xa7863781U, 0x53ce743fU, 0x5daf559eU, 0x54d305d9U, 0x4444db7dU, 0x6bfd8176U, 0xbd84ef7cU, 0x91478a25U, 0x69ea897dU};
_Alignas(16) static const uint32_t in_indices[16] = {0xb62a90fbU, 0xa39d66e0U, 0x57430672U, 0x56bda645U, 0x43c0a699U, 0x3b236348U, 0xcd993ebcU, 0xd96ae684U, 0x045008c4U, 0x992c0c96U, 0x9b68873bU, 0x4e9a2d0eU, 0xf581e0efU, 0xfaadbd44U, 0xa96377a9U, 0x8c2dfae4U};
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
