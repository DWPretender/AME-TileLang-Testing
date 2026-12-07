#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_all_negative.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U, 0x08d90c48U};
_Alignas(16) static const uint32_t in_values[16] = {0xd1b0ab26U, 0xa2c7e949U, 0xcadd4608U, 0xf001271aU, 0x95f9a6bcU, 0xca59ffa9U, 0x8a299423U, 0x953d791bU, 0xc6857f87U, 0xafccd007U, 0x8980bdceU, 0xbcab4b21U, 0x9eb67dc1U, 0x9970efb7U, 0xdf15cac7U, 0x90873233U};
_Alignas(16) static const uint32_t in_indices[16] = {0xf2892edaU, 0xf06dbdbeU, 0xca114a8dU, 0xeccc1c4dU, 0x9788d6c4U, 0xe49d83a7U, 0x6f41533eU, 0x37cda0f7U, 0xa3119284U, 0x427e75feU, 0x28f4a78cU, 0xbbcc0422U, 0x178d68faU, 0xd3254e1eU, 0x0575d9eeU, 0x6ce2cd02U};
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
