#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatadd_ew-u32.val_large_magnitude.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U, 0xa6817e34U};
_Alignas(16) static const uint32_t in_values[16] = {0x8f54330bU, 0x9d289714U, 0xdee3d4dbU, 0x9db6f5d6U, 0xc25fbeebU, 0x959b2dbdU, 0xbda9cd0fU, 0xaf2ad90dU, 0x802dce58U, 0xd8ee1b0eU, 0x828bb1f3U, 0xe7262ae2U, 0xd61207beU, 0x84628219U, 0xf17b9a3aU, 0xf2acfd30U};
_Alignas(16) static const uint32_t in_indices[16] = {0x684d8adfU, 0x271a1308U, 0xa19a2285U, 0x74ad8b72U, 0xaf75ec91U, 0x9c68d116U, 0x857c0e64U, 0x6eed0117U, 0x2171bef2U, 0xf6ccc1deU, 0x7968b563U, 0x588d6636U, 0x1e1ee58fU, 0x774cfabaU, 0x0c569d63U, 0xbf7bebafU};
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
