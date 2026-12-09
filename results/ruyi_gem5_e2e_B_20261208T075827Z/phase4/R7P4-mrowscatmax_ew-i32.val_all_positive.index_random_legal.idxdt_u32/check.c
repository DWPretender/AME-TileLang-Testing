#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-i32.val_all_positive.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U, 0x1f533fb0U};
_Alignas(16) static const uint32_t in_values[16] = {0x60f36c9dU, 0x57d522a3U, 0x4575b961U, 0x08374803U, 0x02faac7bU, 0x1a27281cU, 0x677538c4U, 0x7ea3f4ecU, 0x66dcb71bU, 0x21a3a99fU, 0x5e853b58U, 0x3afd15c5U, 0x621f03a0U, 0x52475e93U, 0x30b4b2e7U, 0x2b74bb16U};
_Alignas(16) static const uint32_t in_indices[16] = {0x3667f581U, 0x08572463U, 0xeaf6b320U, 0xdc16523bU, 0x9ff19536U, 0xebf95987U, 0xbd92a965U, 0x23ebbd33U, 0x626cfd9cU, 0x9ed4b4f1U, 0x214aac72U, 0xc551ba46U, 0x882957faU, 0xb8c0ca55U, 0x4432510cU, 0x52519d8fU};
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
