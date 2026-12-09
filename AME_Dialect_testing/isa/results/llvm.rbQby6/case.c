#include "case_checks.h"
const uint64_t ztt_expected_mcause = 0xffffffffffffffffULL;
extern uint32_t ztt_initial_status;
extern uint64_t state_2;
extern uint32_t output_0[];
static const uint32_t want_0[] = {0x00000001U, 0x00000002U, 0x00000003U, 0x00000004U, 0x00000065U, 0x00000066U, 0x00000067U, 0x00000068U, 0x00000005U, 0x00000006U, 0x00000007U, 0x00000008U, 0x00000069U, 0x0000006aU, 0x0000006bU, 0x0000006cU};
extern uint32_t output_1[];
static const uint32_t want_1[] = {0x00000009U, 0x0000000aU, 0x0000000bU, 0x0000000cU, 0x0000006dU, 0x0000006eU, 0x0000006fU, 0x00000070U, 0x0000000dU, 0x0000000eU, 0x0000000fU, 0x00000010U, 0x00000071U, 0x00000072U, 0x00000073U, 0x00000074U};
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
