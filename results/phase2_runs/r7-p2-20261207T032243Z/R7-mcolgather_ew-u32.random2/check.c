#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7-mcolgather_ew-u32.random2";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolgather_ew(uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static const uint32_t in_src[16] = {0xe77853f3U, 0x069d6e74U, 0x7c563ed5U, 0x9f9219aaU, 0xb0d7afd5U, 0xb2e958bfU, 0x095ee301U, 0x49296992U, 0xfc16db59U, 0x5702315eU, 0x55c34783U, 0x16cc09feU, 0x4ff40ac6U, 0x1f1252a9U, 0x5110bd8fU, 0x5e3b83a8U};
_Alignas(16) static const uint32_t in_indices[16] = {0x2d7a363fU, 0xfa81304fU, 0x1ef76676U, 0x8cfa4328U, 0x57e383e2U, 0x61e16bffU, 0x771928c7U, 0x138e21b2U, 0x6a5095b2U, 0xae83ff06U, 0xe54b2084U, 0x3b901adfU, 0xfd91c6c0U, 0x3e7e7466U, 0xdff26ef2U, 0xad1cfb2fU};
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
