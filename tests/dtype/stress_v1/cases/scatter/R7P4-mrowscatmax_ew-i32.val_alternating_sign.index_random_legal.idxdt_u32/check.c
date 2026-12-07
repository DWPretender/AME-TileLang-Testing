#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_alternating_sign.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U, 0x05260cb0U};
_Alignas(16) static const uint32_t in_values[16] = {0x2aab1d81U, 0x9bca7972U, 0x75b4c1e2U, 0xdc81cbafU, 0x585d5f2bU, 0x998b427fU, 0x03f2271fU, 0xe7898ebaU, 0x5aa882a9U, 0xa41fc283U, 0x0710b796U, 0xd7de02a8U, 0x6657c43bU, 0xf8353e5fU, 0x589c42e0U, 0xfff2f66aU};
_Alignas(16) static const uint32_t in_indices[16] = {0x7a1c109bU, 0xe3d6d4aaU, 0xcc00ee83U, 0x881e2bf6U, 0x1f0be6c3U, 0x8a72f1bcU, 0xdcf6bcebU, 0x8be6057fU, 0xd8e39768U, 0x3dfc2e2cU, 0x1951bd8aU, 0xf973177bU, 0x38f5c5daU, 0x3038f5c4U, 0x4c7c4535U, 0xa1251603U};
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
