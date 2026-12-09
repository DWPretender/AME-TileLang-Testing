#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolgather_ew-f32.dense_nonzero.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolgather_ew(uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static const uint32_t in_src[16] = {0x86ad97d2U, 0x90a63186U, 0xb65a7e26U, 0x5da8c0e5U, 0x3be9dd00U, 0x8d2ba456U, 0xcd37b90bU, 0xb5ccc2e6U, 0x5beb25d3U, 0xeb1b3d16U, 0x223e38f4U, 0x47d25ea8U, 0x3c5f00ceU, 0xe35341ffU, 0xedeea2feU, 0xfe9553b4U};
_Alignas(16) static const uint32_t in_indices[16] = {0xda8b9256U, 0x6330aa78U, 0x8639cebdU, 0xc4b24224U, 0x0ab8a3cdU, 0x9e52e997U, 0x194c15d3U, 0x822abb7eU, 0x88c65192U, 0xa1e54bfaU, 0x3e419c91U, 0x6014b18dU, 0xd2d34113U, 0xcc80ab91U, 0x42b9a49dU, 0x6ac1d5aaU};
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
