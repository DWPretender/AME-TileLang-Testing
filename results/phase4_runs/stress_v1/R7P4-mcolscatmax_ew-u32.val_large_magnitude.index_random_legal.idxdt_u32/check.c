#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_large_magnitude.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU, 0xfc8a241bU};
_Alignas(16) static const uint32_t in_values[16] = {0xcb8ce78cU, 0x8506a527U, 0xbf6429a5U, 0xf18d1d10U, 0xf4a72076U, 0xe2035a9dU, 0xc7776e60U, 0x8dd9aafaU, 0x8eb84165U, 0xf5830fe8U, 0xa11357b4U, 0xd278ac82U, 0xd697efafU, 0xdf242fcaU, 0xd7cece8bU, 0x974af727U};
_Alignas(16) static const uint32_t in_indices[16] = {0xdbb9bf89U, 0xfe4d1ec4U, 0xa00cb73fU, 0x83e20f43U, 0x995c8846U, 0x9471e4feU, 0x43114c81U, 0xb5c69a01U, 0x7cd11a4cU, 0x096e0c31U, 0xde4dc289U, 0xa88f67a1U, 0x26a1b01bU, 0x12139f8fU, 0xddc6dbdfU, 0xc7234520U};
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
