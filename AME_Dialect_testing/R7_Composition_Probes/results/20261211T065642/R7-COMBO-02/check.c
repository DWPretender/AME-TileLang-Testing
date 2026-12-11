#include <stdint.h>
#include <stdio.h>

const char ztt_target[] = "composition_probe";
const uint64_t ztt_expected_mcause = UINT64_MAX;

extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_r7_combo_02_mcolzip_only(void *, void *, void *, void *);

static _Alignas(16) uint32_t input_A[16] = {1U, 2U, 3U, 4U, 5U, 6U, 7U, 8U, 9U, 10U, 11U, 12U, 13U, 14U, 15U, 16U};
static _Alignas(16) uint32_t input_B[16] = {101U, 102U, 103U, 104U, 105U, 106U, 107U, 108U, 109U, 110U, 111U, 112U, 113U, 114U, 115U, 116U};
static _Alignas(16) uint32_t output_A[16];
static _Alignas(16) uint32_t output_B[16];

static const _Alignas(16) uint32_t expected_0[16] = {1U, 101U, 2U, 102U, 5U, 105U, 6U, 106U, 9U, 109U, 10U, 110U, 13U, 113U, 14U, 114U};
static const _Alignas(16) uint32_t expected_1[16] = {3U, 103U, 4U, 104U, 7U, 107U, 8U, 108U, 11U, 111U, 12U, 112U, 15U, 115U, 16U, 116U};

static int check_words(const char *name,
    const uint32_t *actual, const uint32_t *expected)
{
    int errors = 0;
    for (unsigned i = 0; i < 16; ++i) {
        if (actual[i] != expected[i]) {
            fprintf(stderr, "FAIL %s[%u]: actual=%u expected=%u\n",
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
    __asm__ volatile("csrr %0, 0xcc3" : "=r"(owner_csr) :: "memory");
    if (!(owner_csr & 1ULL)) {
        fprintf(stderr, "FAIL ownership CSR\n");
        ame_test_release();
        return 2;
    }
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_r7_combo_02_mcolzip_only(input_A, input_B, output_A, output_B);
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t status = 0;
    __asm__ volatile("csrr %0, 0x800" : "=r"(status) :: "memory");
    ame_test_release();
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t owner_after = 0;
    __asm__ volatile("csrr %0, 0xcc3" : "=r"(owner_after) :: "memory");
    if (owner_after & 1ULL) {
        fprintf(stderr, "FAIL AME release\n");
        ++errors;
    }
    if (status != 0) {
        fprintf(stderr, "FAIL AMESTATUS=0x%llx\n",
            (unsigned long long)status);
        ++errors;
    }
    errors += check_words("OUT0", output_A, expected_0);
    errors += check_words("OUT1", output_B, expected_1);
    if (!errors) fprintf(stderr, "PASS case\n");
    return errors ? 1 : 0;
}
