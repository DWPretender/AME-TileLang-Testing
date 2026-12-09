#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_all_positive.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U, 0x0e63bde6U};
_Alignas(16) static const uint32_t in_values[16] = {0x202fc685U, 0x25b4c157U, 0x55316df8U, 0x0292c08cU, 0x5a79935bU, 0x796447c0U, 0x201c0423U, 0x15a36c81U, 0x32ce098fU, 0x332b0464U, 0x499fd3a8U, 0x2cf251e6U, 0x69380c51U, 0x7600c323U, 0x685e08fdU, 0x046de808U};
_Alignas(16) static const uint32_t in_indices[16] = {0x3075a9d9U, 0xc3cc2933U, 0xe82f2c7fU, 0x520e465fU, 0x443a1b29U, 0xc005ae7dU, 0x592fe7e4U, 0x9ebe791cU, 0x82fbd767U, 0x7c283ec8U, 0xf76cd775U, 0x1691bb5aU, 0x3cbe8900U, 0x3c5a9059U, 0xd8b34cccU, 0xba70d840U};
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
