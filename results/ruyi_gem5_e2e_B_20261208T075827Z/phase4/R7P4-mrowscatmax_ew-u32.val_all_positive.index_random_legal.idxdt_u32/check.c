#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_all_positive.index_random_legal.idxdt_u32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U, 0x8ff091e5U};
_Alignas(16) static const uint32_t in_values[16] = {0xefd8793bU, 0xd0cc0d91U, 0x4b08dea2U, 0x7b124cc5U, 0x6575b8e5U, 0x3ee7904aU, 0xc4a75f2dU, 0x14fed9ecU, 0x368ef21eU, 0xe634d275U, 0xa95d4a5aU, 0x5f590202U, 0x0c4f2aa9U, 0xcd5f8e42U, 0xb850300dU, 0x391696bcU};
_Alignas(16) static const uint32_t in_indices[16] = {0x2ae3d5caU, 0xd52ecefbU, 0x1d633071U, 0x722e7aacU, 0xd929cc4aU, 0x81bbf6f6U, 0xa5f6c143U, 0xb46cc4d0U, 0xc6f83a99U, 0x1ea0e3bcU, 0xc7571421U, 0x9f4eab11U, 0x53cf55bcU, 0x84e2b22bU, 0xb77b1d79U, 0x7c6a6f15U};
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
