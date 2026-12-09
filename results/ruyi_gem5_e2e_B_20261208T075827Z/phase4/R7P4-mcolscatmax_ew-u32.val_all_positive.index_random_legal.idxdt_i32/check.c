#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-u32.val_all_positive.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU, 0xb549822eU};
_Alignas(16) static const uint32_t in_values[16] = {0xa2098e8aU, 0x75fe0127U, 0xcedab88bU, 0x9ac48c1fU, 0x850da039U, 0xd9e16d1dU, 0xbd1cc521U, 0x4d1ef648U, 0x5685718dU, 0x8064f3a0U, 0xdd1c4ed8U, 0xd8167214U, 0xa18d7059U, 0xde17b77eU, 0x965b35ceU, 0xa446c6abU};
_Alignas(16) static const uint32_t in_indices[16] = {0xb41c7e15U, 0x72be1a77U, 0x89ccd1e4U, 0xad0b3188U, 0xf519c30eU, 0x68bb2922U, 0xafcc522eU, 0xb4d87809U, 0xcfc37facU, 0xd9687474U, 0x61d698acU, 0xcb063f2fU, 0x8c2d0be0U, 0xc1256969U, 0x267deb63U, 0x2aa17e62U};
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
    probe_mcolscatmax_ew((uint32_t *)in_dst, (uint32_t *)in_values, (uint32_t *)in_indices, out0);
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
