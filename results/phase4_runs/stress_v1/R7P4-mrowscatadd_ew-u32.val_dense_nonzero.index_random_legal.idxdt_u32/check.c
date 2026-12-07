#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-u32.val_dense_nonzero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U, 0x3b8e60b5U};
_Alignas(16) static const uint32_t in_values[16] = {0xe1faeffaU, 0xf80ceae0U, 0xa15f1316U, 0xbad810a4U, 0x6c55e383U, 0xf31afcf6U, 0x121b9af8U, 0x98f30c64U, 0xe0cedadeU, 0x590f7a91U, 0xef976838U, 0x8842b9deU, 0x48941277U, 0x44b299faU, 0x76e84179U, 0xc652e6e3U};
_Alignas(16) static const uint32_t in_indices[16] = {0xba35fc8aU, 0xc9152a69U, 0x3c11c2daU, 0xf4ee528eU, 0xe6bb93b6U, 0x93eae318U, 0x36e49645U, 0x3a175f1aU, 0x4f55f504U, 0x07d42939U, 0xcfc06a7dU, 0x261ed9acU, 0x21779576U, 0xab4d46bfU, 0xf42d262fU, 0xd1874caeU};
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
