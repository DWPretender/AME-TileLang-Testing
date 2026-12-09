#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolgather_ew-i32.large_magnitude.index_repeated.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolgather_ew(uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static const uint32_t in_src[16] = {0x4cb64d0fU, 0x9a1b588aU, 0x60d127f8U, 0xa96e4bc1U, 0x67082f19U, 0x81153f22U, 0x6d16ac6bU, 0x4a975a45U, 0xb63cc5f7U, 0x88fb3cf8U, 0x5aa6cd25U, 0x4acdeae3U, 0x98065356U, 0x4f51c129U, 0x6b0c6448U, 0xb8fac090U};
_Alignas(16) static const uint32_t in_indices[16] = {0x00000002U, 0x00000003U, 0x00000002U, 0x00000003U, 0x00000001U, 0x00000001U, 0x00000003U, 0x00000003U, 0x00000000U, 0x00000001U, 0x00000000U, 0x00000001U, 0x00000003U, 0x00000000U, 0x00000000U, 0x00000003U};
_Alignas(16) static uint32_t out0[16] = {0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU, 0xdeadbeefU};
int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
        return 2;
    }
    fprintf(stderr, "ACQUIRE owner=0x%016llx\n", (unsigned long long)owner);
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_mcolgather_ew((uint32_t *)in_src, (uint32_t *)in_indices, out0);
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
    fprintf(stderr, "IN_SRC=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_src[i]);
    fprintf(stderr, "\n");
    fprintf(stderr, "IN_INDICES=");
    for (int i = 0; i < 16; i++) fprintf(stderr, "%08x,", in_indices[i]);
    fprintf(stderr, "\n");
    return 0;
}
