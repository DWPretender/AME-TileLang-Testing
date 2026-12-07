#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-f32.val_reverse_ramp.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U, 0x40e00000U};
_Alignas(16) static const uint32_t in_values[16] = {0x41800000U, 0x41700000U, 0x41600000U, 0x41500000U, 0x41400000U, 0x41300000U, 0x41200000U, 0x41100000U, 0x41000000U, 0x40e00000U, 0x40c00000U, 0x40a00000U, 0x40800000U, 0x40400000U, 0x40000000U, 0x3f800000U};
_Alignas(16) static const uint32_t in_indices[16] = {0x1049a111U, 0x18c41979U, 0x989d8dc6U, 0x27ce333aU, 0xbcc82d80U, 0x65eb6b94U, 0x93d5b0ecU, 0x70ca5967U, 0xc43f8815U, 0x0ae9ffe2U, 0x12729b00U, 0x30cbd9ebU, 0x08c8274eU, 0xed833184U, 0x1e234da3U, 0x111ce885U};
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
