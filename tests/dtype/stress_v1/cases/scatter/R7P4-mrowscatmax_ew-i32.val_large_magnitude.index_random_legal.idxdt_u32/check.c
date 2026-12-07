#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_large_magnitude.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U, 0x45004946U};
_Alignas(16) static const uint32_t in_values[16] = {0x85b04626U, 0xbb4da201U, 0x4256f764U, 0xaaf1a5b9U, 0x4da96bc3U, 0x42ce9950U, 0x9032cc99U, 0x606f9c57U, 0x8b690727U, 0x782fa7daU, 0x65e436dcU, 0x7c4c90a7U, 0x7f32da7aU, 0xada9119fU, 0x911c1291U, 0x427e501aU};
_Alignas(16) static const uint32_t in_indices[16] = {0xfb2bc034U, 0xd32cd2f2U, 0xb51659abU, 0x5dd68d43U, 0x8934b465U, 0x6ce29843U, 0x63c2ab80U, 0xd2d844c4U, 0x746b0953U, 0x826af3b4U, 0xcb3025a0U, 0x9878b349U, 0x11e10769U, 0xd71423caU, 0x1c073dd0U, 0x565ec029U};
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
