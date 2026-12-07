# VOID — first execution of R7-REPRO-01 as a *verification* run (the observations are valid, the predictions were not)

The script registered the expected exit codes in SHELL notation (139 = 128 + SIGSEGV 11, 134 = 128 + SIGABRT 6) but
compared them with Python's subprocess returncode, which reports a signal-killed child as -signum (-11, -6).  Three
predictions therefore evaluated to False although the tools behaved exactly as the historical issues describe:

  H-01  translate 2x2: rc -11 (SIGSEGV), nothing on stdout/stderr; 4x4 control rc 0       -> matches issue 01
  H-02  llc 8x8:      rc -6  (SIGABRT), "LLVM ERROR: ZTT matrix shape does not match the
                                    selected xame profile"; from the translated and the attached .ll -> matches issue 02
  H-04b asm:          "msettyp<TAB>m0, zero" -- the prediction compared against a space-separated string

H-03a, H-03b, H-04a held.  Nothing was re-run to obtain a different observation: this directory keeps the untouched
first record (reproduction.json + work/).  The valid verification is ../reproduction.json, produced by the corrected
script (signal-aware comparison, whitespace-normalised assembly matching) from a second, independent execution.
