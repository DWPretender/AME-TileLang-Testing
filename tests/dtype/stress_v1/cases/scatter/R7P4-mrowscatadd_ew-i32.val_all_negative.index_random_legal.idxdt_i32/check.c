#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_all_negative.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U, 0x2cfadb40U};
_Alignas(16) static const uint32_t in_values[16] = {0xdf1409d7U, 0xa669d318U, 0xdda05999U, 0xc3c0bc36U, 0xd1cb7af6U, 0xaf268d5cU, 0x98d97c3cU, 0xb86ffae8U, 0xabad8045U, 0xcd8baf3bU, 0xb3ac6fd4U, 0xaee3046fU, 0xb6ebd99fU, 0xab4eb20bU, 0xa56de4bbU, 0xafac9675U};
_Alignas(16) static const uint32_t in_indices[16] = {0xe8b60625U, 0xee923a56U, 0xc050fd80U, 0x46b59389U, 0xe8b4337fU, 0xf547cd80U, 0xa7a4badeU, 0xf929eba8U, 0x125adc54U, 0x4795361bU, 0x6c6c6b9dU, 0xcb7dcf4bU, 0x1263de90U, 0x68db187fU, 0xc2466ed5U, 0x28110509U};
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
