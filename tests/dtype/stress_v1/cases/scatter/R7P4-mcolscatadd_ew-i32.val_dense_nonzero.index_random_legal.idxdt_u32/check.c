#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-i32.val_dense_nonzero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU, 0x4cc1b37dU};
_Alignas(16) static const uint32_t in_values[16] = {0xc90311baU, 0xbe5c6b26U, 0xc6f2dd8bU, 0xad6c1817U, 0x08409394U, 0xb61b5a78U, 0x54649d98U, 0x3f4d5ce9U, 0x194d6934U, 0xf4270177U, 0xb399d78bU, 0xe4a1eb7eU, 0x0ca6f49fU, 0x4a0cc712U, 0xa6717206U, 0x00c93625U};
_Alignas(16) static const uint32_t in_indices[16] = {0xba5fe438U, 0x2de494a0U, 0x4c2f3397U, 0xf7085791U, 0x53047397U, 0xc1c19ddbU, 0x5fc62209U, 0xe910bfa2U, 0x02490fdeU, 0x7181964fU, 0x16ea052fU, 0xdb024aeeU, 0x975ca428U, 0x26ea2f57U, 0x873ca55eU, 0xf6c7d89fU};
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
