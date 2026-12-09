/* Checker for the AME Dialect route. The matrix result comes only from the
 * Buddy-MLIR generated ame_case kernel; this file checks the gem5 profile,
 * calls the generated wrapper and compares every word with the expectation
 * that was derived independently of the compiler. */
#include <stdint.h>
#include <stdio.h>

#include "case_data.h"
#include "case_checks.h"

int main(void)
{
    unsigned long len, uds, owner, mstatus;
    __asm__ volatile("csrr %0, 0xcc0" : "=r"(len));
    __asm__ volatile("csrr %0, 0xcc1" : "=r"(uds));
    __asm__ volatile("csrr %0, 0xcc3" : "=r"(owner));
    __asm__ volatile("csrr %0, mstatus" : "=r"(mstatus));
    fprintf(stderr, "N=%lu UDS=%lu owner=%lu MS=%lu\n", len, uds, owner & 1, (mstatus >> 23) & 3);
    if (len != 4 || uds != 32 || (owner & 1) || !((mstatus >> 23) & 3)) {
        fprintf(stderr, "UNRESOLVED profile or initial state\n");
        return 2;
    }

    uint64_t status = run_case();
    fprintf(stderr, "ACTUAL amestatus 0x%lx\n", (unsigned long)status);
    int errors = check_state("amestatus", status, ztt_expect_status);
    for (unsigned i = 0; i < ZTT_WANT_COUNT; ++i)
        errors += check_words(ztt_want[i].name, ztt_want[i].actual, ztt_want[i].want, 16);
    if (!errors)
        fprintf(stderr, "PASS case\n");
    return errors ? 1 : 0;
}
