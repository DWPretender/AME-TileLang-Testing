#include "case_checks.h"
const uint64_t ztt_expected_mcause = 0xffffffffffffffffULL;
extern uint32_t ztt_initial_status;
extern uint64_t state_1;
extern uint32_t output_0[];
static const uint32_t want_0[] = {0x00000009U, 0x00000014U, 0xffffff9aU, 0xffffff99U, 0xffffff98U, 0x00000009U, 0x0000001eU, 0xffffff95U, 0x0000000aU, 0x00000006U, 0x00000009U, 0x00000009U, 0x00000003U, 0x00000001U, 0x00000004U, 0x00000028U};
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
