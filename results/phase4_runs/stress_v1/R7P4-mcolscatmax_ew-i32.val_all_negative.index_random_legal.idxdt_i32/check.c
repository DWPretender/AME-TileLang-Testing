#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "R7P4-mcolscatmax_ew-i32.val_all_negative.index_random_legal.idxdt_i32";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatmax_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t in_dst[16] = {0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU, 0x158ab95aU};
_Alignas(16) static const uint32_t in_values[16] = {0xaad44f9fU, 0xda96252bU, 0x93f8f655U, 0xcbee04a2U, 0xa1419c3bU, 0xfe668fa4U, 0xa649e19fU, 0x99ed9af9U, 0xd194a6a5U, 0xbe1a2c63U, 0x8499c925U, 0xa79e6b98U, 0xb3ffd354U, 0xaf6193b3U, 0xd833d1cbU, 0xcc854f51U};
_Alignas(16) static const uint32_t in_indices[16] = {0xaf8152b3U, 0x74a5b5c0U, 0x207f0300U, 0x3eb73ae8U, 0xc4da97d6U, 0x62874dfdU, 0x584e8ac5U, 0xb032ae47U, 0x8489ec9cU, 0x0bc12a4cU, 0x19caee11U, 0x516364d7U, 0x06024bbbU, 0x256c0a04U, 0x33b1b0beU, 0xd793e713U};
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
