#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-u32.val_dense_nonzero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U, 0xcb45a219U};
_Alignas(16) static const uint32_t in_values[16] = {0xa1f24391U, 0x63b691b0U, 0xbc2118cbU, 0x13691dfdU, 0xb0b42375U, 0xc31e6211U, 0xa1773b4cU, 0x355c043bU, 0xeeacd9dcU, 0xd23f2ee9U, 0x8f125669U, 0x0da7a341U, 0x0dca7054U, 0xfbb75afaU, 0x04b43c36U, 0x51375692U};
_Alignas(16) static const uint32_t in_indices[16] = {0x2954c856U, 0x55fa7c9cU, 0x08b07c49U, 0xd9aca512U, 0x6f24294eU, 0xfdef6726U, 0xf8fa392cU, 0x7db2a09eU, 0x990e67b0U, 0x9894cc11U, 0x15297c66U, 0xd7ffa387U, 0x87ed6db5U, 0x32cd6f62U, 0xb4ee8921U, 0x9e174aceU};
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
