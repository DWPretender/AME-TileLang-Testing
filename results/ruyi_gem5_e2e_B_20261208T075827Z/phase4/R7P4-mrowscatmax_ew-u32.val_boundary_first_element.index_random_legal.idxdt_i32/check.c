#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_boundary_first_element.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU, 0xc90a43fbU};
_Alignas(16) static const uint32_t in_values[16] = {0xffffffffU, 0x00000307U, 0x00000307U, 0x00000307U, 0xffffffffU, 0x00000307U, 0x00000307U, 0x00000307U, 0xffffffffU, 0x00000307U, 0x00000307U, 0x00000307U, 0xffffffffU, 0x00000307U, 0x00000307U, 0x00000307U};
_Alignas(16) static const uint32_t in_indices[16] = {0x75e3dfd1U, 0x90942e0cU, 0xf8663bb4U, 0x7c026ae6U, 0x3bec95a7U, 0xc3190c8eU, 0xf80f5bf1U, 0x2cb17ef8U, 0x2df1048fU, 0xb0d09f31U, 0xcd75728bU, 0xeec33821U, 0x062ebb60U, 0x81515288U, 0x9a99175cU, 0x075d14d1U};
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
    probe_mrowscatmax_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
