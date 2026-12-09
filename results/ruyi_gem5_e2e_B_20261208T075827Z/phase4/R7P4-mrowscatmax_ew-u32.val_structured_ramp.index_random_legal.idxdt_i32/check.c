#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_structured_ramp.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U, 0xd8cfbf88U};
_Alignas(16) static const uint32_t in_values[16] = {0x00000001U, 0x00000002U, 0x00000003U, 0x00000004U, 0x00000005U, 0x00000006U, 0x00000007U, 0x00000008U, 0x00000009U, 0x0000000aU, 0x0000000bU, 0x0000000cU, 0x0000000dU, 0x0000000eU, 0x0000000fU, 0x00000010U};
_Alignas(16) static const uint32_t in_indices[16] = {0xd838109bU, 0xa86d2598U, 0xfe4a9690U, 0x7ce91d29U, 0xd3501b05U, 0x1a27191dU, 0x94f2086aU, 0x2ee5573dU, 0xa27dc642U, 0x7c5c044eU, 0xb8e08c50U, 0x3f43679dU, 0x9a7032cdU, 0x3a6ae9d5U, 0xb969f87aU, 0x56255b9cU};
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
