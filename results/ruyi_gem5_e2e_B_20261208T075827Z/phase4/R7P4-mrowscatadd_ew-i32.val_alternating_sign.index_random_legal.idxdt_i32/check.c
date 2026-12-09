#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatadd_ew-i32.val_alternating_sign.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU, 0x413433fbU};
_Alignas(16) static const uint32_t in_values[16] = {0x1f1b64daU, 0xefe9490bU, 0x180a976bU, 0xabe23db1U, 0x72b056e6U, 0xed4e22d0U, 0x793406c1U, 0xfa453792U, 0x195313c6U, 0x9af4481bU, 0x07b5cb42U, 0x94a94009U, 0x1e7a8daaU, 0xc6be9aaaU, 0x32e46b61U, 0xc74f71afU};
_Alignas(16) static const uint32_t in_indices[16] = {0xefcbfb11U, 0xcf4f8984U, 0x4a433800U, 0xef7ff4b6U, 0x60d3e6e2U, 0x33bdf3c4U, 0x080aa869U, 0x2a7c673bU, 0x92ca2aeaU, 0xf615ec36U, 0x6166d325U, 0x91325d23U, 0x6156000fU, 0x825e392fU, 0xead62ceaU, 0x569deaccU};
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
