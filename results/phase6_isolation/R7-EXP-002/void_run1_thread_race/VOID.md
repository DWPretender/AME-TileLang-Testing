# VOID — first execution of R7-EXP-002 (do not use)

This first run used a THREAD pool while monkey-patching the module global `run_phase2.run` inside each
worker. With 16 threads every worker overwrote the other workers' interception, so (a) the per-case count of
intercepted link commands is meaningless (observed 0..10 per case and mode, 3086 instead of 2516) and (b) the
guarantee that no link / gem5 command ever reached the tools cannot be given from this run's own records.

The experiment script's safety assertion caught it (`all_exactly_one_interception_per_case_and_mode = false`,
exit code 1). The four substantive predictions happened to hold in this run, but the run is VOID; the valid
execution is the second run (../summary.json, ../sweep.jsonl) which installs the interception once per worker
PROCESS (multiprocessing, spawn context) and asserts exactly one intercepted link command per run.
