#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "phase1_reduce_fp_quickcheck";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_reduce(uint32_t *, uint32_t *, uint32_t *);
/* A: every column of row r holds a[r], a = [1, NaN, -0, +0] */
_Alignas(16) static uint32_t src_a[32] = {
    0x3f800000u, 0x3f800000u, 0x3f800000u, 0x3f800000u,
    0x7fc00000u, 0x7fc00000u, 0x7fc00000u, 0x7fc00000u,
    0x80000000u, 0x80000000u, 0x80000000u, 0x80000000u,
    0x00000000u, 0x00000000u, 0x00000000u, 0x00000000u,   /* logical square 0 */
    0x00000000u, 0x00000000u, 0x00000000u, 0x00000000u,
    0x80000000u, 0x80000000u, 0x80000000u, 0x80000000u,
    0x7fc00000u, 0x7fc00000u, 0x7fc00000u, 0x7fc00000u,
    0x3f800000u, 0x3f800000u, 0x3f800000u, 0x3f800000u}; /* logical square 1 (packed slot 1; ignored by a unit-sized type) */
/* B: every column of row r holds b[r], b = [2, 4, 8, 16] */
_Alignas(16) static uint32_t src_b[32] = {
    0x40000000u, 0x40000000u, 0x40000000u, 0x40000000u,
    0x40800000u, 0x40800000u, 0x40800000u, 0x40800000u,
    0x41000000u, 0x41000000u, 0x41000000u, 0x41000000u,
    0x41800000u, 0x41800000u, 0x41800000u, 0x41800000u,   /* logical square 0 */
    0x41800000u, 0x41800000u, 0x41800000u, 0x41800000u,
    0x41000000u, 0x41000000u, 0x41000000u, 0x41000000u,
    0x40800000u, 0x40800000u, 0x40800000u, 0x40800000u,
    0x40000000u, 0x40000000u, 0x40000000u, 0x40000000u}; /* logical square 1 */
_Alignas(16) static uint32_t dst_init[32];  /* md pre-state; reduce overwrites every cell */
_Alignas(16) static uint32_t out_a[32], out_b[32];

static void run(const char *name, uint32_t *src, uint32_t *out)
{
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_reduce(dst_init, src, out);
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t st = 0;
    __asm__ volatile("csrr %0, 0x800" : "=r"(st) :: "memory");
    fprintf(stderr, "RESULT %s AMESTATUS=0x%016llx\n", name, (unsigned long long)st);
    for (int sq = 0; sq < 2; ++sq) {
        for (int r = 0; r < 4; ++r) {
            fprintf(stderr, "  sq%d row%d:", sq, r);
            for (int c = 0; c < 4; ++c)
                fprintf(stderr, " %08x", out[16 * sq + 4 * r + c]);
            fprintf(stderr, "\n");
        }
    }
}

int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "FAIL acquire\n");
        return 2;
    }
    run("A", src_a, out_a);
    run("B", src_b, out_b);
    ame_test_release();
    return 0;
}
