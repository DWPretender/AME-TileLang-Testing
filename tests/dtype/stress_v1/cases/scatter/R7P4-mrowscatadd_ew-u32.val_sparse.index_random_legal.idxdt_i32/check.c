#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-u32.val_sparse.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU, 0x0905152aU};
_Alignas(16) static const uint32_t in_values[16] = {0x0000032bU, 0xfffffdceU, 0x00000000U, 0x00000000U, 0x00000000U, 0x0000006aU, 0x00000000U, 0x00000000U, 0x00000000U, 0x00000000U, 0x00000000U, 0x00000000U, 0x00000000U, 0x00000000U, 0x00000000U, 0x00000000U};
_Alignas(16) static const uint32_t in_indices[16] = {0xdcf90563U, 0x97347bd8U, 0xb8bab8b8U, 0x6a067f63U, 0x5925b070U, 0x22310b30U, 0x2ece4c83U, 0xf1fb8c45U, 0x058a0f77U, 0x76feeb98U, 0x45ceb397U, 0x40d38f20U, 0x2d9cd4faU, 0x7c98f38fU, 0x5db28270U, 0xced0eaaaU};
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
