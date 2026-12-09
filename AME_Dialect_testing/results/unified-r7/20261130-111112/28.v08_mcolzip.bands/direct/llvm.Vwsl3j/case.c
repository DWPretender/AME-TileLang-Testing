#include "case_checks.h"
const uint64_t ztt_expected_mcause = 0xffffffffffffffffULL;
extern uint32_t ztt_initial_status;
extern uint64_t state_2;
extern uint32_t output_0[];
static const uint32_t want_0[] = {0x00000065U, 0x000001f5U, 0x00000066U, 0x000001f6U, 0x000000c9U, 0x00000259U, 0x000000caU, 0x0000025aU, 0x0000012dU, 0x000002bdU, 0x0000012eU, 0x000002beU, 0x00000191U, 0x00000321U, 0x00000192U, 0x00000322U};
extern uint32_t output_1[];
static const uint32_t want_1[] = {0x00000067U, 0x000001f7U, 0x00000068U, 0x000001f8U, 0x000000cbU, 0x0000025bU, 0x000000ccU, 0x0000025cU, 0x0000012fU, 0x000002bfU, 0x00000130U, 0x000002c0U, 0x00000193U, 0x00000323U, 0x00000194U, 0x00000324U};
int verify_generated(void)
{
    int status = ztt_generated();
    if (status != 0) { fprintf(stderr, "UNRESOLVED case setup\n"); return status; }
    if (ztt_initial_status != 0x0U) {
        fprintf(stderr, "UNRESOLVED initial amestatus=0x%08x\n", ztt_initial_status);
        return 2;
    }
    int errors = 0;
    errors += check_state("amestatus", state_2, 0x0ULL);
    errors += check_words("m0", output_0, want_0, 16);
    errors += check_words("m1", output_1, want_1, 16);
    if (!errors) fprintf(stderr, "PASS case\n");
    return errors ? 1 : 0;
}
