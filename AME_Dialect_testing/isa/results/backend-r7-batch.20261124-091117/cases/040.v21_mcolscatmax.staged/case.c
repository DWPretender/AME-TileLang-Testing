#include "case_checks.h"
const uint64_t ztt_expected_mcause = 0xffffffffffffffffULL;
extern uint32_t ztt_initial_status;
extern uint64_t state_1;
extern uint32_t output_0[];
static const uint32_t want_0[] = {0xffffff38U, 0xffffff37U, 0xffffff36U, 0x00000028U, 0x00000008U, 0x00000007U, 0x00000005U, 0xffffff31U, 0xffffff30U, 0xffffff2fU, 0x00000003U, 0x00000004U, 0x00000009U, 0x00000009U, 0xffffff2aU, 0xffffff29U};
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
    errors += check_words("m0", output_0, want_0, 16);
    if (!errors) fprintf(stderr, "PASS case\n");
    return errors ? 1 : 0;
}
