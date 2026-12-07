#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolgather_ew-u32.dense_nonzero.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolgather_ew(uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static const uint32_t in_src[16] = {0xcefb3373U, 0x5a2e8ce9U, 0x7da6a4eeU, 0x981834e6U, 0x06c019efU, 0xa37bac19U, 0x6f932358U, 0x897f6646U, 0x11a1ecafU, 0x41da20b3U, 0xb312a206U, 0xd2ee4770U, 0xa1d7cb07U, 0x68b42d3cU, 0x7ff9c30dU, 0xd62539b9U};
_Alignas(16) static const uint32_t in_indices[16] = {0x86734067U, 0xef188a9eU, 0x02983dddU, 0x1967dd50U, 0x17faf7fdU, 0x5a233565U, 0x7a0a71dbU, 0x7a666148U, 0x01d4cad8U, 0xcadc9a8fU, 0xae75c084U, 0x627ffe64U, 0x6748b4f3U, 0x49401d64U, 0x3a0e4335U, 0xc6695ec6U};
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
