#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_all_negative.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U, 0x3273daf0U};
_Alignas(16) static const uint32_t in_values[16] = {0xdca17c28U, 0xce8ab942U, 0xf798cb8dU, 0xc82a800eU, 0xae4f1bdaU, 0xa8409c1aU, 0xf0d31b66U, 0xcc41b196U, 0xf3fd00e4U, 0xeaf2bfd8U, 0x993c1aa9U, 0x90658c8aU, 0x847458eaU, 0xdf1a96a8U, 0xb4e4b2aeU, 0xacd7c6d5U};
_Alignas(16) static const uint32_t in_indices[16] = {0xa14f5fbeU, 0x992cab27U, 0xbac0967cU, 0xf59075afU, 0xb8925010U, 0xb3b53803U, 0x1c605c37U, 0x0c35876bU, 0xa6f72e9dU, 0xbbf36b31U, 0x759306efU, 0xaeef1534U, 0xbeadd136U, 0x06aef922U, 0xe585f9e2U, 0xe460ca1aU};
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
