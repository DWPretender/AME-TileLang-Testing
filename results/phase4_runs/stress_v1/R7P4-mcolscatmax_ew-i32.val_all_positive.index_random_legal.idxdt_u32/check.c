#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_all_positive.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU, 0x2c208abeU};
_Alignas(16) static const uint32_t in_values[16] = {0x11f56641U, 0x69c8e7bbU, 0x20093eb1U, 0x3891fe66U, 0x41d5d6e8U, 0x5adc52c5U, 0x183c803eU, 0x0b866973U, 0x19bc5240U, 0x6474c3feU, 0x1d470178U, 0x5bd85fddU, 0x33dc053cU, 0x3672d65aU, 0x7dcfe0eeU, 0x343ea020U};
_Alignas(16) static const uint32_t in_indices[16] = {0x4487fbc3U, 0xc5c34409U, 0x2757abafU, 0x049a67a6U, 0x7f1547dbU, 0x87ba80d1U, 0x803f5349U, 0xbb986aecU, 0xf69044c4U, 0x646cb535U, 0x8fafac51U, 0xd51f017fU, 0xa9387258U, 0x5737b4f8U, 0xce4909f7U, 0x947ce231U};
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
