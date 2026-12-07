#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-u32.val_large_magnitude.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U, 0x51f2b045U};
_Alignas(16) static const uint32_t in_values[16] = {0xacf5630cU, 0xb8fe0cc1U, 0x98093e7aU, 0xea9891acU, 0xc993daa7U, 0x8ca674edU, 0xf1098833U, 0xcc9344a1U, 0xdecdba12U, 0xbef4eac6U, 0xbd73d1faU, 0xe94ad6c1U, 0xa6e50156U, 0xf1f30d50U, 0x81ea739cU, 0x87b07e99U};
_Alignas(16) static const uint32_t in_indices[16] = {0x91d155c2U, 0x40a984f9U, 0x4f592f6fU, 0x5da81309U, 0x832bcc55U, 0xc06eece9U, 0xbe8f7876U, 0x151c87dfU, 0xff78d9ceU, 0x38556151U, 0x4b5d76acU, 0xbe58788cU, 0x47300a26U, 0xe8e363f9U, 0x9b8d13e3U, 0xe1a46c1eU};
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
