#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-u32.val_large_magnitude.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U, 0x3b482928U};
_Alignas(16) static const uint32_t in_values[16] = {0xf3a76d9eU, 0xd26361ccU, 0xf2cc4562U, 0xf6280eb1U, 0xc148a110U, 0xd74a50cbU, 0x8d2d4b91U, 0xb730431cU, 0xcd89877dU, 0xd0616388U, 0xe0da72cfU, 0xc4da2b75U, 0xd3c51090U, 0x9d4c7f06U, 0xff6d9606U, 0xe4345cd5U};
_Alignas(16) static const uint32_t in_indices[16] = {0xec86221cU, 0x90c19879U, 0xfea83a47U, 0x97fd361cU, 0x1208b86bU, 0x9527c82fU, 0x288fcfe5U, 0x4cd5c424U, 0xe8eb7037U, 0x55ccfe8bU, 0x29b36b87U, 0x357630caU, 0xd9f1cba2U, 0x27ec9c4eU, 0x30d09f41U, 0x4b89751cU};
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
