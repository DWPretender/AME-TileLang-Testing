#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_large_magnitude.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU, 0x0053519cU};
_Alignas(16) static const uint32_t in_values[16] = {0x587ce6f9U, 0x45d5d090U, 0x87c33b86U, 0x9dec816cU, 0x8a4ce3d6U, 0x7580b9f1U, 0x433f974aU, 0x44cfca72U, 0x6423a89bU, 0xb7718be2U, 0x7f31eaefU, 0x8323d29dU, 0x64ab506aU, 0xba7aeaa7U, 0x5c739052U, 0xb2abc9aaU};
_Alignas(16) static const uint32_t in_indices[16] = {0x780807c3U, 0xc7d86e84U, 0x647c7e59U, 0x17b49a56U, 0x66d9e528U, 0x8ce87520U, 0x430362e5U, 0xa6247f48U, 0xba0b588cU, 0x7d8550b1U, 0x0bddd96dU, 0xd83ee8edU, 0x1e4545a8U, 0x218a6b4fU, 0xdbb3808bU, 0xacb87865U};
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
