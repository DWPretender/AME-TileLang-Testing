#include "case_checks.h"
const uint64_t ztt_expected_mcause = 0xffffffffffffffffULL;
extern uint32_t ztt_initial_status;
extern uint64_t state_2;
extern uint32_t output_0[];
static const uint32_t want_0[] = {0x00000037U, 0x00000042U, 0x0000004dU, 0x00000058U, 0x00000063U, 0x0000006fU, 0x0000007aU, 0x00000085U, 0x00000090U, 0x0000009bU, 0x000000a6U, 0x000000b1U, 0x00000000U, 0x00000000U, 0x00000000U, 0x00000000U};
extern uint32_t output_1[];
static const uint32_t want_1[] = {0x0000000bU, 0x00000016U, 0x00000021U, 0x0000002cU, 0x00000037U, 0x00000042U, 0x0000004dU, 0x00000058U, 0x00000063U, 0x0000006fU, 0x0000007aU, 0x00000085U, 0x00000090U, 0x0000009bU, 0x000000a6U, 0x000000b1U};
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
    errors += check_words("m2", output_1, want_1, 16);
    if (!errors) fprintf(stderr, "PASS case\n");
    return errors ? 1 : 0;
}
