#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_dense_nonzero.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU, 0x5defe47bU};
_Alignas(16) static const uint32_t in_values[16] = {0xca5af1d8U, 0xc19a07dbU, 0x7e3d09bcU, 0x1fde2b8dU, 0xb881e657U, 0x73751544U, 0xa44130ccU, 0x8af127edU, 0x5e5b1acfU, 0xaebd7815U, 0xa28464d6U, 0x1fe26078U, 0xefaa3ac8U, 0x3ed6f252U, 0x8cf5c65fU, 0xc5dc41b2U};
_Alignas(16) static const uint32_t in_indices[16] = {0x1b350578U, 0xec060642U, 0x037db977U, 0x9e32e01eU, 0x1285d4c7U, 0x2b789978U, 0x8f24fdb5U, 0xe85e9b84U, 0xb55db32eU, 0x986bb451U, 0x537096eeU, 0x02cbac66U, 0x484dba46U, 0x8c03301cU, 0x359c1437U, 0x64f42d72U};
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
