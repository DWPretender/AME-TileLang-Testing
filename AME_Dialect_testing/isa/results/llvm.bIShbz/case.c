#include "case_checks.h"
const uint64_t ztt_expected_mcause = 0xffffffffffffffffULL;
extern uint64_t state_0;
extern uint64_t state_1;
int verify_generated(void)
{
    int status = ztt_generated();
    if (status != 0) { fprintf(stderr, "UNRESOLVED case setup\n"); return status; }
    int errors = 0;
    errors += check_state("a0", state_0, 0x1ULL);
    errors += check_state("ameown", state_1, 0x1ULL);
    if (!errors) fprintf(stderr, "PASS case\n");
    return errors ? 1 : 0;
}
