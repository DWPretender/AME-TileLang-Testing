#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-mrowscatmax_ew-u32.random0";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xfffffff8U, 0xfffffffcU, 0x00000008U, 0xfffffffdU, 0x00000006U, 0x00000006U, 0xffffffffU, 0x00000004U, 0x00000000U, 0xfffffffdU, 0x00000006U, 0x00000007U, 0x00000005U, 0x00000001U, 0xfffffffdU, 0xfffffffdU};
_Alignas(16) static const uint32_t in_values[16] = {0x00000005U, 0x00000005U, 0xfffffff9U, 0xffffffffU, 0xfffffffaU, 0x00000001U, 0x00000001U, 0xfffffffaU, 0xffffffffU, 0xfffffffcU, 0x00000008U, 0x00000003U, 0xfffffffeU, 0x00000001U, 0x00000003U, 0x00000008U};
_Alignas(16) static const uint32_t in_indices[16] = {0x64c8a284U, 0x850ed0d8U, 0x7f959e4bU, 0x8756ec01U, 0x8395c057U, 0xd13f0c5fU, 0x01a898fbU, 0xdf6dbc9aU, 0xead2cf71U, 0xd29febecU, 0x3d007e3cU, 0xe3cb4c2aU, 0x1edd7051U, 0xb99e7a6eU, 0x5e23f05bU, 0xa428206aU};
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
