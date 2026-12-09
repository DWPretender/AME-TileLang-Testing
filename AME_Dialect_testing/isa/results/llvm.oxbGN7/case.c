#include "case_checks.h"
const uint64_t ztt_expected_mcause = 0xffffffffffffffffULL;
extern uint32_t ztt_initial_status;
extern uint64_t state_1;
extern uint64_t state_2;
extern uint32_t output_0[];
static const uint32_t want_0[] = {0x3f800000U, 0x40000000U, 0x40400000U, 0x40800000U, 0x41000000U, 0x40e00000U, 0x40c00000U, 0x40a00000U, 0x41100000U, 0x41300000U, 0x41500000U, 0x41700000U, 0x41800000U, 0x41600000U, 0x41400000U, 0x41200000U};
int verify_generated(void)
{
    int status = ztt_generated();
    if (status != 0) { fprintf(stderr, "UNRESOLVED case setup\n"); return status; }
    if (ztt_initial_status != 0x0U) {
        fprintf(stderr, "UNRESOLVED initial amestatus=0x%08x\n", ztt_initial_status);
        return 2;
    }
    int errors = 0;
    errors += check_state("amestatus", state_1, 0x0ULL);
    errors += check_state("amefflags", state_2, 0x0ULL);
    errors += check_words("m2", output_0, want_0, 16);
    if (!errors) fprintf(stderr, "PASS case\n");
    return errors ? 1 : 0;
}
