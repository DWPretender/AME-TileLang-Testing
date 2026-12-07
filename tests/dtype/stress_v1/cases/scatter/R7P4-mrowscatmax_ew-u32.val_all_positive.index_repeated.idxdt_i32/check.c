#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mrowscatmax_ew-u32.val_all_positive.index_repeated.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU, 0x0c3fea5fU};
_Alignas(16) static const uint32_t in_values[16] = {0x788b1d1aU, 0x64d9ed36U, 0xfee70188U, 0xd615bf39U, 0xe9620198U, 0x3d82ec1bU, 0x9c621202U, 0xef6d8296U, 0x59222ca0U, 0xf767ffe5U, 0xbf040fe4U, 0x3a735b4aU, 0x9c5271d9U, 0x0e00cae0U, 0x5947f994U, 0xd7950008U};
_Alignas(16) static const uint32_t in_indices[16] = {0x00000003U, 0x00000003U, 0x00000002U, 0x00000002U, 0x00000002U, 0x00000000U, 0x00000002U, 0x00000000U, 0x00000003U, 0x00000001U, 0x00000003U, 0x00000001U, 0x00000002U, 0x00000002U, 0x00000003U, 0x00000003U};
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
