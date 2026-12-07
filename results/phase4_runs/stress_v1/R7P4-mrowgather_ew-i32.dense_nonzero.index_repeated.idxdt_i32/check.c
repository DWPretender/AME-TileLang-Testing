#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowgather_ew-i32.dense_nonzero.index_repeated.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowgather_ew(uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static const uint32_t in_src[16] = {0xd74b20c3U, 0xe7f1cb28U, 0x7c653e65U, 0x3b267284U, 0x26b64646U, 0xdbdf1548U, 0xe6db4d08U, 0x34d83b7dU, 0x68a298c9U, 0xda6d2843U, 0xd0bf47f4U, 0x02a702a9U, 0x4e6060e0U, 0x483a64b2U, 0xf52b1e69U, 0xd593ccfeU};
_Alignas(16) static const uint32_t in_indices[16] = {0x00000003U, 0x00000001U, 0x00000001U, 0x00000003U, 0x00000003U, 0x00000002U, 0x00000002U, 0x00000003U, 0x00000001U, 0x00000001U, 0x00000002U, 0x00000002U, 0x00000001U, 0x00000001U, 0x00000003U, 0x00000003U};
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
    probe_mrowgather_ew((uint32_t *)in_src, (uint32_t *)in_indices, out0);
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
