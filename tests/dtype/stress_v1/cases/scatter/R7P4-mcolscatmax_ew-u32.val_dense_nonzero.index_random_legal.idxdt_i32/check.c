#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_dense_nonzero.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU, 0x3f0db7bcU};
_Alignas(16) static const uint32_t in_values[16] = {0xa3855c9eU, 0x6674937dU, 0xc0d5af4fU, 0xa06a4353U, 0xc2cede88U, 0x2b11d427U, 0x3a3e2112U, 0x7ac25e96U, 0x0898a2c6U, 0x067b287bU, 0x86b55664U, 0x0aba3b33U, 0xd5e03014U, 0x0c505646U, 0x4a4ad5a7U, 0x4515335fU};
_Alignas(16) static const uint32_t in_indices[16] = {0x11e52e30U, 0xda0ed35bU, 0xc3e34e21U, 0x72b4b343U, 0x78e78fa1U, 0x7df82febU, 0x521b106dU, 0x3711e1f1U, 0x80c0e91bU, 0x78ba6b94U, 0x052c46d6U, 0x8f7b79e0U, 0x474534f8U, 0xf1b226e3U, 0x3f34cfe8U, 0xe9aa2216U};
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
