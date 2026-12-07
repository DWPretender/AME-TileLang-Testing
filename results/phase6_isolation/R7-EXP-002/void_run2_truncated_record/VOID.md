# VOID — second execution of R7-EXP-002 (do not use)

The interception was already per worker process (multiprocessing, spawn context) and the experiment's safety
assertion again returned exit code 1, this time for a defect of the experiment script, not of the run:
  * the script expected ONE intercepted link command per run, but the runner -- by design -- falls back to the
    Ruyi object when the Buddy link does not succeed, so exactly TWO link commands are attempted per run
    (Buddy object, then Ruyi object).  Observed: 2 for all 2516 runs, no exception.
  * the script stored only the first 300 characters of each intercepted command, which cut off the part that
    names the object and the output ELF, so the "was the link command" test could not but fail.
No link, no gem5 and no disassembler ran (no ELF anywhere, scratch removed).  The four substantive predictions
held again (1255 NO_POOL_FIX_IS_NOOP, 3 POOL_FIX_CHANGES_OBJECT).  Kept for the record; the valid execution is
the third run (../summary.json, ../sweep.jsonl), which records sha256 + length + tail of every intercepted
command and asserts the order Buddy-link, Ruyi-fallback-link for every run.
