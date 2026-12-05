#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "phase1_dtype_probe";
const uint64_t ztt_expected_mcause = UINT64_MAX;
extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mcolscatadd_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);
_Alignas(16) static uint32_t ztt_input_dst[16] = {0x00000001U, 0x0000000cU, 0x00000017U, 0x00000022U, 0x0000002dU, 0x00000038U, 0x00000043U, 0x0000004eU, 0x00000059U, 0x00000064U, 0x0000006fU, 0x0000007aU, 0x00000085U, 0x00000090U, 0x0000009bU, 0x000000a6U};
_Alignas(16) static uint32_t ztt_input_values[16] = {0x00000026U, 0x00000031U, 0x0000003cU, 0x00000047U, 0x00000052U, 0x0000005dU, 0x00000068U, 0x00000073U, 0x0000007eU, 0x00000089U, 0x00000094U, 0x0000009fU, 0x000000aaU, 0x000000b5U, 0x000000c0U, 0x000000cbU};
_Alignas(16) static uint32_t ztt_input_indices[16] = {0x0000004bU, 0x00000056U, 0x00000061U, 0x0000006cU, 0x00000077U, 0x00000082U, 0x0000008dU, 0x00000098U, 0x000000a3U, 0x000000aeU, 0x000000b9U, 0x000000c4U, 0x000000cfU, 0x000000daU, 0x000000e5U, 0x000000f0U};
_Alignas(16) static uint32_t ztt_output_0[16] = {0};
int verify_generated(void)
{
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "FAIL acquire owner=0x%016llx\n", (unsigned long long)owner);
        return 2;
    }
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_mcolscatadd_ew(ztt_input_dst, ztt_input_values, ztt_input_indices, ztt_output_0);
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t st = 0;
    __asm__ volatile("csrr %0, 0x800" : "=r"(st) :: "memory");
    ame_test_release();
    /* Report, do not judge: Phase 1 only asks whether gem5 accepts the tuple. */
    fprintf(stderr, "AMESTATUS=0x%016llx\n", (unsigned long long)st);
    return 0;
}
