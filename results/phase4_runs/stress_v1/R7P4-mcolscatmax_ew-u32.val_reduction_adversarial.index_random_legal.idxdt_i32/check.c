#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_reduction_adversarial.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU, 0xc9aa055dU};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x00000001U, 0x00000002U, 0x00000001U, 0x00000001U, 0x00000002U, 0x00000001U, 0xffffffffU, 0x00000002U, 0x00000001U, 0xffffffffU, 0x00000001U, 0x00000001U, 0xffffffffU, 0x00000001U, 0x00000002U};
_Alignas(16) static const uint32_t in_indices[16] = {0xac738998U, 0x353dfa38U, 0x6bac43ebU, 0xa74e0da3U, 0xdced1e8eU, 0x7506784aU, 0x5190dcffU, 0x874dec40U, 0xd8055e7dU, 0x126e7770U, 0x759650aeU, 0x343425dbU, 0x39e69ccbU, 0x862f4c6fU, 0x8cac48cbU, 0xdf777911U};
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
    probe_mcolscatmax_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
