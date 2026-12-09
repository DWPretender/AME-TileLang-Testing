#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_all_negative.index_repeated.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU, 0x476a2c0cU};
_Alignas(16) static const uint32_t in_values[16] = {0x9dec5d6cU, 0x997bc9d8U, 0x9deb2a9eU, 0xc7125e2eU, 0xcd3fa807U, 0xde44b038U, 0xc5b94a30U, 0xb267581fU, 0xacbd9e1cU, 0xd7f5b91dU, 0x8a0f664fU, 0xfcb5d8d9U, 0xd60e0479U, 0xc5ebbb91U, 0xd119433bU, 0x92a74afdU};
_Alignas(16) static const uint32_t in_indices[16] = {0x00000001U, 0x00000003U, 0x00000003U, 0x00000001U, 0x00000002U, 0x00000002U, 0x00000003U, 0x00000003U, 0x00000001U, 0x00000003U, 0x00000003U, 0x00000001U, 0x00000003U, 0x00000002U, 0x00000003U, 0x00000002U};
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
