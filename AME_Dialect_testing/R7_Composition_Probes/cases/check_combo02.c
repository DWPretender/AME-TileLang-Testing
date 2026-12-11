#include <stdint.h>
#include <stdio.h>
const char ztt_target[] = "manual_composition_probe";
const uint64_t ztt_expected_mcause = UINT64_MAX;



extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);

extern void probe_r7_combo_02_mcolzip_only(
    void *in0_ptr,
    void *in1_ptr,
    void *out0_ptr,
    void *out1_ptr
);

static _Alignas(16) uint32_t input_A[16] = {
    1, 2, 3, 4,
    5, 6, 7, 8,
    9, 10, 11, 12,
    13, 14, 15, 16
};

static _Alignas(16) uint32_t input_B[16] = {
    101, 102, 103, 104,
    105, 106, 107, 108,
    109, 110, 111, 112,
    113, 114, 115, 116
};

static _Alignas(16) uint32_t output_A[16];
static _Alignas(16) uint32_t output_B[16];

static const uint32_t expected_A[16] = {
    1, 101, 2, 102,
    5, 105, 6, 106,
    9, 109, 10, 110,
    13, 113, 14, 114
};

static const uint32_t expected_B[16] = {
    3, 103, 4, 104,
    7, 107, 8, 108,
    11, 111, 12, 112,
    15, 115, 16, 116
};

static int check_words(
    const char *name,
    const uint32_t *actual,
    const uint32_t *expected
) {
    int errors = 0;

    for (unsigned i = 0; i < 16; ++i) {
        if (actual[i] != expected[i]) {
            fprintf(stderr,
                "FAIL %s[%u]: actual=%u expected=%u\n",
                name, i, actual[i], expected[i]);
            ++errors;
        }
    }

    return errors;
}

int verify_generated(void)
{
    int errors = 0;

    uint64_t owner = ame_test_acquire();

    if (!(owner & 1ULL)) {
        fprintf(stderr, "FAIL AME acquire\n");
        return 2;
    }

    uint64_t owner_csr = 0;
    __asm__ volatile("csrr %0, 0xcc3"
        : "=r"(owner_csr) :: "memory");

    if (!(owner_csr & 1ULL)) {
        fprintf(stderr, "FAIL AME ownership CSR\n");
        ame_test_release();
        return 2;
    }

    __asm__ volatile("csrw 0x800, zero" ::: "memory");

    probe_r7_combo_02_mcolzip_only(
        input_A,
        input_B,
        output_A,
        output_B
    );

    __asm__ volatile("fence rw, rw" ::: "memory");

    uint64_t actual_status = 0;
    __asm__ volatile("csrr %0, 0x800"
        : "=r"(actual_status) :: "memory");

    ame_test_release();

    __asm__ volatile("fence rw, rw" ::: "memory");

    uint64_t owner_after = 0;
    __asm__ volatile("csrr %0, 0xcc3"
        : "=r"(owner_after) :: "memory");

    if (owner_after & 1ULL) {
        fprintf(stderr, "FAIL AME release\n");
        ++errors;
    }

    if (actual_status != 0) {
        fprintf(stderr, "FAIL AMESTATUS=0x%llx\n",
            (unsigned long long)actual_status);
        ++errors;
    }

    errors += check_words("A", output_A, expected_A);
    errors += check_words("B", output_B, expected_B);

    if (!errors)
        fprintf(stderr, "PASS case\n");

    return errors ? 1 : 0;
}
