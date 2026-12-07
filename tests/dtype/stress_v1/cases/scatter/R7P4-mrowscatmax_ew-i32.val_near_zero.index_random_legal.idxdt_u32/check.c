#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_near_zero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U, 0x3e4d2850U};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x00000000U, 0x00000002U, 0x00000003U, 0xfffffffeU, 0x00000002U, 0xfffffffdU, 0x00000002U, 0xffffffffU, 0x00000000U, 0xfffffffeU, 0xffffffffU, 0xfffffffdU, 0xfffffffeU, 0x00000001U, 0xfffffffdU};
_Alignas(16) static const uint32_t in_indices[16] = {0x2c531451U, 0x0bdfc728U, 0x7bdd9354U, 0x294d0688U, 0x85fdb36aU, 0x7f0e77f3U, 0x032980a7U, 0xc505ff38U, 0xc4c2a806U, 0x90198984U, 0x907b2bacU, 0x9c94cb05U, 0x533ed259U, 0x6d22aa2fU, 0x9caa1b1cU, 0x5734e2f0U};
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
