#include <stdint.h>
#include <stdio.h>

const char ztt_target[] = "manual_dialect_probe";
const uint64_t ztt_expected_mcause = UINT64_MAX;

extern uint64_t ame_test_acquire(void);
extern void ame_test_release(void);
extern void probe_mrowunzip_ew(uint32_t *, uint32_t *, uint32_t *, uint32_t *);

_Alignas(16) static uint32_t ztt_input_m0[16] = {0x00000001U, 0x00000002U, 0x00000003U, 0x00000004U, 0x00000005U, 0x00000006U, 0x00000007U, 0x00000008U, 0x00000009U, 0x0000000aU, 0x0000000bU, 0x0000000cU, 0x0000000dU, 0x0000000eU, 0x0000000fU, 0x00000010U};
_Alignas(16) static uint32_t ztt_input_m1[16] = {0x00000065U, 0x00000066U, 0x00000067U, 0x00000068U, 0x00000069U, 0x0000006aU, 0x0000006bU, 0x0000006cU, 0x0000006dU, 0x0000006eU, 0x0000006fU, 0x00000070U, 0x00000071U, 0x00000072U, 0x00000073U, 0x00000074U};
_Alignas(16) static uint32_t ztt_output_m0[16] = {0};
_Alignas(16) static uint32_t ztt_output_m1[16] = {0};
static const uint32_t ztt_expect_m0[16] = {0x00000001U, 0x00000002U, 0x00000003U, 0x00000004U, 0x00000009U, 0x0000000aU, 0x0000000bU, 0x0000000cU, 0x00000065U, 0x00000066U, 0x00000067U, 0x00000068U, 0x0000006dU, 0x0000006eU, 0x0000006fU, 0x00000070U};
static const uint32_t ztt_expect_m1[16] = {0x00000005U, 0x00000006U, 0x00000007U, 0x00000008U, 0x0000000dU, 0x0000000eU, 0x0000000fU, 0x00000010U, 0x00000069U, 0x0000006aU, 0x0000006bU, 0x0000006cU, 0x00000071U, 0x00000072U, 0x00000073U, 0x00000074U};
static const uint64_t ztt_expect_status = 0x0000000000000000ULL;

static int check_words(const char *name, const uint32_t *actual, const uint32_t *want)
{
    int errors = 0;
    for (unsigned i = 0; i < 16; ++i) {
        if (actual[i] != want[i]) {
            fprintf(stderr, "FAIL %s[%u]: actual=0x%08x expected=0x%08x\n", name, i, actual[i], want[i]);
            ++errors;
        }
    }
    return errors;
}

int verify_generated(void)
{
    int errors = 0;
    uint64_t owner = ame_test_acquire();
    if ((owner & 1ULL) == 0) {
        fprintf(stderr, "FAIL AME acquire: owner result=0x%016llx\n", (unsigned long long)owner);
        return 2;
    }
    uint64_t owner_csr = 0;
    __asm__ volatile("csrr %0, 0xcc3" : "=r"(owner_csr) :: "memory");
    if ((owner_csr & 1ULL) == 0) {
        fprintf(stderr, "FAIL AME acquire: ameown CSR bit is not set (0x%016llx)\n", (unsigned long long)owner_csr);
        ame_test_release();
        return 2;
    }
    fprintf(stderr, "PASS AME acquire (owner CSR=0x%016llx)\n", (unsigned long long)owner_csr);
    __asm__ volatile("csrw 0x800, zero" ::: "memory");
    probe_mrowunzip_ew(ztt_input_m0, ztt_input_m1, ztt_output_m0, ztt_output_m1);
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t actual_status = 0;
    __asm__ volatile("csrr %0, 0x800" : "=r"(actual_status) :: "memory");
    ame_test_release();
    __asm__ volatile("fence rw, rw" ::: "memory");
    uint64_t owner_after = 0;
    __asm__ volatile("csrr %0, 0xcc3" : "=r"(owner_after) :: "memory");
    if (owner_after & 1ULL) {
        fprintf(stderr, "FAIL AME release: owner bit remains set (0x%016llx)\n", (unsigned long long)owner_after);
        ++errors;
    } else {
        fprintf(stderr, "PASS AME release (owner CSR=0x%016llx)\n", (unsigned long long)owner_after);
    }
    if (actual_status != ztt_expect_status) {
        fprintf(stderr, "FAIL amestatus: actual=0x%016llx expected=0x%016llx\n", (unsigned long long)actual_status, (unsigned long long)ztt_expect_status);
        ++errors;
    } else {
        fprintf(stderr, "PASS amestatus=0x%016llx\n", (unsigned long long)actual_status);
    }
    errors += check_words("m0", ztt_output_m0, ztt_expect_m0);
    errors += check_words("m1", ztt_output_m1, ztt_expect_m1);
    if (!errors) fprintf(stderr, "PASS case\n");
    return errors ? 1 : 0;
}
