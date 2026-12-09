#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-u32.val_all_positive.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U, 0x53f8a0c6U};
_Alignas(16) static const uint32_t in_values[16] = {0x25df5670U, 0xc4e7be4fU, 0x1b3e85fdU, 0x53868f89U, 0x615cca54U, 0x381023e0U, 0x5f7efc28U, 0xa80217f4U, 0xe2afeff6U, 0xf1e44b10U, 0xa68895ebU, 0x448bc312U, 0xb8fd45cfU, 0xd599c2e3U, 0xa5d4a8dbU, 0xef8f0b5dU};
_Alignas(16) static const uint32_t in_indices[16] = {0xc06e7498U, 0xe4198752U, 0xba1b8f7fU, 0x7e4a0d0bU, 0x5c028ea9U, 0xd28183c6U, 0xf4c8a26dU, 0xaeebae6fU, 0x5fcc3d2bU, 0x2a3b2d8bU, 0x92f95884U, 0x7953b268U, 0x6aae8420U, 0xaa0a9b44U, 0x54e70cafU, 0xdff4dccaU};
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
