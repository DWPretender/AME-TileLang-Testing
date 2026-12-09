#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_all_negative.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U, 0x50743a97U};
_Alignas(16) static const uint32_t in_values[16] = {0xfdcf7239U, 0x8785b623U, 0xbbeb39e1U, 0xec2269f2U, 0xc557143eU, 0xd8ec1ad0U, 0xfa39e1dbU, 0xcc979b00U, 0x8c19d35cU, 0x92a47c00U, 0x9a8f5b5fU, 0xcc518c86U, 0xe4206d32U, 0xf4d63ecdU, 0xe1aac31cU, 0xfe3d7864U};
_Alignas(16) static const uint32_t in_indices[16] = {0xf1c17a51U, 0xa308389fU, 0x826c0e97U, 0x0a0f2716U, 0xc1e6208fU, 0x93900ff2U, 0x888389f2U, 0xb59d21b7U, 0x51060ec7U, 0x8050d7c6U, 0x1fc910fdU, 0x482ceff1U, 0x597a5354U, 0x1e0a483cU, 0x42320b4cU, 0xc127daa8U};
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
