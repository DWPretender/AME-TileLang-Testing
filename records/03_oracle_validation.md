# Phase 3 — Oracle Validation Report (独立参考模型与 Oracle)

Date: 2026-12-07  ·  Oracle `ame-oracle/1.0`  ·  Policy `oracle-policy/1.0`  ·  Repo HEAD before this phase: `6ae1ab07`
Spec: Ztt v0.6  ·  Workspace: `/home/dw/AME_Dialect_verification_v2`  ·  Phase-2 manifest: `data/test_case_manifest.jsonl` (1258 cases, unmodified)

Companion documents: `docs/oracle_policy.md` (normative comparison rules, interpretation items E1–E10), `records/03_oracle_inventory.md` (input inventory), `records/WORKLOG.md` (per-subtask log), `records/decisions.md` (D-042…).

---

## 1. What was done (完成事项)

| Sub-task | Deliverable | Evidence |
|---|---|---|
| 0. Read-only inventory of every listed input; content read from the repo, not inferred from file names | `records/03_oracle_inventory.md` | all inputs exist; 1238 legal cases have inputs + gem5 outputs; 20 negatives; 12 chained zip↔unzip; 252 packed-layout cases; packed-index negatives carry 8-word (i16) / 4-word (u8) index arrays |
| 1. Independent IEEE core for E5M10 / E8M7 / E8M23 (exact-rational RNE, denormals, ±Inf, canonical qNaN, signed zero) — **no host FPU for BF16, no FP32 detour for FP16/BF16** | `src/reference/ame_fp.py`, `tests/reference/check_ame_fp.py` | host binary32/binary16 cross-check 0 / 400 000 mismatches; all 131 072 finite f16 / bf16 patterns round-trip; independent integer encoders 0 mismatches |
| 2. 20-instruction reference model strictly from the Ztt v0.6 Operation texts (gather / id / shift / zip / unzip / reduce-add / max / min / scatter-add / max, row & col, N = 4, packed squares) — **does not call any AME intrinsic, does not read DUT, Dialect, LLVM, Buddy, Ruyi or gem5 code** | `src/reference/ame_model.py`, `tests/reference/test_golden.py` (41 hand-derived golden samples with derivation), `tests/reference/check_model_vs_numpy.py` | 41 / 41 golden pass; NumPy differential: int 0 / 40 000, f32 0 / 20 000, f16 0 / 20 000, 5-tree sets 0 / 40 000, permutations 0 / 5 000 mismatches |
| 3. `FP_ASSOC_SET`: all 5 binary trees over 4 leaves, every node rounded in the destination dtype, fixed leaf order k = 0..3 (E3); set membership, **not** a tolerance; a wider “any leaf order” set is computed for the INCONCLUSIVE case | `ame_model.all_association_results`, `compare_oracle.compare_assoc_set` | the one non-trivial case recomputed independently with exact `Fraction` arithmetic → set `{0, 1.0, 2.0}` confirmed |
| 4. Comparison harness over all 1258 cases: Oracle vs. gem5 actual; negatives by contract; per-case manifest with all required fields | `src/reference/compare_oracle.py`, `data/test_case_manifest.phase3.jsonl`, `data/oracle_comparison.phase3.csv`, `data/oracle_mismatches.phase3.json`, `results/phase3_oracle/compare_log.txt` | see §3 |
| 5. Discriminating-power check of the harness itself (in-memory mutation of the actual output, no file touched) | `tests/reference/check_harness_discrimination.py` | 5 373 mutations applied → **0 undetected**; 917 identity mutations skipped; 100 / 100 negative-contract violations detected |
| 6. Cross-check of the Phase-2 *prose* expectations with the Oracle | `tests/reference/check_prose_claims.py` | 10 claims × cases = 2580 (claim, case) pairs: **2263 PASS**, 313 NOT_EXERCISED, 4 FAIL (all one Phase-2 prose error, §5), 0 EXC. Erratum 2026-12-07: previously written as "2263 pairs: 2159 PASS". Both numbers were wrong — the script's TOTAL line prints n blank and shows 2263 in the PASS column; the sum of the per-claim n is 2580. Identity per claim: n = PASS + FAIL + NOT_EXERCISED + EXC (10/10). 2159 cannot be reproduced from the script output. |
| 7. Normative policy + interpretation items | `docs/oracle_policy.md` | E1–E10 each with adopted reading, alternative, evidence |
| 8. SHA-256 of every new file | `records/phase3_files.sha256` | §7 |

Not done (by design, out of Phase-3 scope): mixed-dtype tuples (E5/E6), `ms1 == md` aliasing, custom datatypes, any change to Phase-1/2 files, any re-run of gem5, any Phase-4 mutation.

---

## 2. Per-instruction implementation degree (每条指令的实现程度)

All 20 instructions are implemented in `ame_model.py` from the spec text and have at least one hand-derived golden sample.  “Legal” / “Neg” = Phase-2 cases compared.

| Instruction | Ztt § | Model function | Golden samples | Legal | Neg | Comparison | Degree |
|---|---|---|---|---|---|---|---|
| mcolgather.ew | 6.25 | `gather_col` | 5 (identity, reverse, duplicate, high bits/negative, FP bit-preserving) | 53 | 3 | EXACT_BITWISE(+FP_SPECIAL) | full (single square; packed = unsupported tuple, spec) |
| mrowgather.ew | 6.107 | `gather_row` | 1 (row ≠ col identity, diagonal) | 53 | 3 | EXACT_BITWISE(+FP_SPECIAL) | full |
| mcolid.ew | 6.26 | `id_col` | 1 (≠ row) | 2 | 1 | EXACT_BITWISE | full |
| mrowid.ew | 6.108 | `id_row` | 1 | 2 | 1 | EXACT_BITWISE | full |
| mcolshift.ew.x | 6.27 | `shift_col` | 4 (0, ±1, ±N & beyond, low-32-bit signed rs1, FP +0 fill) | 45 | 0 | EXACT_BITWISE(+FP_SPECIAL) | full |
| mrowshift.ew.x | 6.109 | `shift_row` | 1 (direction) | 45 | 0 | EXACT_BITWISE(+FP_SPECIAL) | full |
| mcolzip.ew / mrowzip.ew | 6.29 / 6.111 | `zip_col/row` | 2 + round-trip ×2 dtypes + FP bit-for-bit | 29 / 29 | 0 | EXACT_BITWISE(+FP_SPECIAL) | full |
| mcolunzip.ew / mrowunzip.ew | 6.28 / 6.110 | `unzip_col/row` | 2 + round-trip | 29 / 29 | 0 | EXACT_BITWISE(+FP_SPECIAL) | full |
| mreduceadd.{col,row} | 6.100/6.101 | `reduce_line` (int ascending fold; FP 5 trees) | 7 (int wrap, FP exact, assoc set, no-zero-term, NaN/Inf, overflow, packed f16/bf16) | 99 / 99 | 0 | int: EXACT_BITWISE; FP: FP_ASSOC_SET | full for same-dtype md/ms1 |
| mreducemax.{col,row} | 6.102/6.103 | `max_elem` fold | 2 (signed/unsigned, NaN, ±0 tie, exact selection) | 90 / 90 | 0 | EXACT_BITWISE(+FP_SPECIAL) | full |
| mreducemin.{col,row} | 6.104/6.105 | `min_elem` fold | 2 | 90 / 90 | 0 | EXACT_BITWISE(+FP_SPECIAL) | full |
| m{row,col}scatadd.ew | 6.113/6.114 | `scatter_add` (ascending row-major, staged) | 4 (row/col, duplicate index, FP staged rounding, order) | 91 / 91 | 3 / 3 | EXACT_BITWISE(+FP_SPECIAL) | full for same-dtype md/ms1 |
| m{row,col}scatmax.ew | 6.115/6.116 | `scatter_max` | 2 (row/col, FP NaN & signed zero) | 91 / 91 | 3 / 3 | EXACT_BITWISE(+FP_SPECIAL) | full for same-dtype md/ms1 (E6) |

(Section numbers taken from the Ztt v0.6 table of contents, `docs/_spec_extract/Ztt-v0.6.fulltext.txt` ln 99–105, 185–189; identical to `ame_model.SPEC_SECTION`.)

Datatypes covered by the model: i32, u32, f32 (32-bit), f16 and bf16 (packed, two squares per register, decoded per Ztt §2.3/§2.3.2/§2.5).  Index datatypes u32 (legal) and i16/u8/FP32 (negative contract) are handled.

---

## 3. How many of the 1258 cases received an independent-oracle comparison (多少用例获得独立 Oracle 比较)

| Category | Count | What “compared” means here |
|---|---|---|
| **Legal cases with an Oracle expected output compared bit-for-bit against gem5** | **1238** | Oracle output saved per case (`oracle_output` + `oracle_output_hash`), compared on raw destination-dtype bit patterns |
| of which: integer / data-movement exact | 668 | `EXACT_BITWISE` |
| of which: FP exact + special-value class/sign/pattern check | 432 | `EXACT_BITWISE+FP_SPECIAL` |
| of which: FP reduce-add set membership | 138 | `FP_ASSOC_SET` |
| **Negative cases — contract check only, no Oracle output** | **20** | `AMESTATUS_ONLY` (UN = 1 exactly, md not written, no trap, ownership released).  These are **not** an Oracle-output comparison and are reported separately. |
| `json_expected_match` | 1258 × `N/A_NO_NUMERIC_EXPECTED_IN_PHASE2` | Phase 2 stored **no numeric expected output** for any case (E9).  The Oracle is the first numeric expectation for these cases; there is no historical numeric oracle to compare with.  The Phase-2 prose expectations were cross-checked instead (§5). |

So the honest statement is: **1238 cases had an independent Oracle expected output compared against the gem5 actual; 20 cases were judged by the unsupported-tuple contract; 0 cases had a historical numeric expected to compare with.**

---

## 4. Status counts (PASS / FAIL / INCONCLUSIVE / UNSUPPORTED / NOT_RUN)

| Status | All | Legal | Negative |
|---|---|---|---|
| PASS | 1258 | 1238 | 20 |
| FAIL | 0 | 0 | 0 |
| INCONCLUSIVE | 0 | 0 | 0 |
| UNSUPPORTED | 0 | 0 | 0 |
| NOT_RUN | 0 | 0 | 0 |

By dtype (legal): i32 342, u32 326, f32 318, f16 126, bf16 126 — all PASS.
By ELF actually run (Phase 2): Buddy-LLVM 1255 (1235 legal + 20 neg), Ruyi-LLVM 3 (legal).

**This uniform PASS is not the whole story and is not to be read as “1258 proofs”.**  What it legitimately means, and what it does not:

* It means: for every legal case the gem5 output equals the spec-derived expectation (or, for 138 FP reduce-add cases, lies in the spec-permitted set), and the harness that produced the verdict was shown to detect 5 373 / 5 373 injected mutations.
* It does **not** mean the Phase-2 data is strong.  Of the 138 `FP_ASSOC_SET` verdicts, **137 are effectively exact comparisons** because the data makes all 5 trees agree; only 1 case actually exercised the set logic (§6).  The 20 negative PASSes are contract checks, not output comparisons.
* It does not say anything about the association tree the DUT uses (§6), about mixed dtypes, or about hardware.

---

## 5. Real semantic differences (真实语义差异) — none found

**No DUT-vs-spec semantic difference was found in any of the 1238 legal cases or the 20 negative contracts.**  Specifically confirmed against the spec text (not against a DUT-derived expectation):

* row/col orientation of every reduction, gather and scatter (the golden tests that distinguish them failed when *my* hand derivation confused them — the model was right each time);
* index = low 2 bits of the low-32-bit U32 raw value (`0xFFFFFFFF → 3`, `0x10 → 0`); a non-integer index datatype is an unsupported tuple;
* shift amount = low 32 bits of rs1 as signed two's complement (`0x1_0000_0001 → +1`, `INT64_MIN → 0`), zero fill = all-zero bits (+0 for FP), no wrap;
* zip/unzip split by first/second half with bit-for-bit copy (NaN payloads, sNaN, −0 preserved);
* integer reduce-add: first element seeds, ascending, wrap mod 2^32;
* FP max/min: NaN → canonical qNaN, −0/+0 tie → +0 / −0, same-sign zeros keep sign, exact selection;
* FP reduce-add: RNE per node in the destination precision, no semantic-zero term (`[−0]*4 → −0` on the 3 cases that contain such a line), Inf + (−Inf) → qNaN, overflow → ±Inf;
* scatter: ascending row-major, first contribution reads pre-instruction md, later ones read the staged result (FP rounding per step), md unchanged elsewhere;
* unsupported tuple: `amestatus == 0x1` exactly, md not written (OUT0 equals the probe-loaded md image), no trap, ownership released;
* canonical qNaN = f32 `0x7FC00000` / bf16 `0x7FC0` / f16 `0x7E00` on all 466 FP arithmetic cases (E1 evidence).

---

## 6. What turned out to be test-data / historical-expectation errors (哪些属于测试数据 / 历史期望错误)

These are **errors in Phase-2 metadata**, not DUT defects.  Phase-2 files are **not modified**; both sides are recorded in the Phase-3 manifest and here.

| # | Item | Cases | Finding | Classification |
|---|---|---|---|---|
| M1 | `oracle_method = FP_ASSOC_SET` declared “order-dependent” | 18 (3 dtypes × 2 dirs × {add_order_dep, random0, random1}) | Oracle computes all 5 trees: **17 of 18 are single-valued**.  Only `R7-mreduceadd_col-bf16.add_order_dep` has a real set `{0, 1.0, 2.0}`.  The Phase-2 label was assigned without computing. | Phase-2 declaration error (over-claim of order dependence).  Consequence for Phase 4: the `add_order_dep` inputs for f16/f32 and for all `.row` cases do **not** discriminate association trees. |
| M2 | prose “[inputs identical -> outputs identical]” | 4 (`R7-m{col,row}{zip,unzip}_ew-i32.same_value`) | False per Ztt §6.28/6.29: ms1 = first halves of A and B, ms2 = second halves; with A == B the outputs differ (each element interleaved with its twin).  Oracle **and** gem5 agree on the spec reading. | Phase-2 prose error. |
| M3 | No numeric expected output anywhere | 1258 | `case.json` has only `expected_behavior` (prose), `oracle_method`, `boundary_category`.  Task spec asked for “Oracle vs historical JSON expected”; there is nothing numeric to compare with.  Recorded as `N/A`, not fabricated. | Phase-2 design gap (not an error of values). |
| M4 | Evidence gap for E4 “no semantic-zero term” | 138 FP reduce-add | Only 3 cases (`mreduceadd_col-{f16,bf16,f32}.all_neg_zero`) contain an all-(−0) line; no `.row` case does; `signed_zero` cases mix −0 with 1.0 (absorbed). | Phase-2 coverage gap. |
| M5 | `records/02_phase_report.md` path named in the Phase-3 instruction | — | File does not exist at that path; the Phase-2 report is `records/phase_reports/02_phase_report.md` (commit `cba2d519`). | Path discrepancy only. |

Not errors of the test data (checked, found correct): packed-index negative cases carry 8-word (i16) / 4-word (u8) index arrays — correct for the narrower element, not missing data; the 12 chained zip↔unzip cases record both instructions in `trace_ame_counts`.

### Errors found in the Oracle / harness itself during this phase (fixed, recorded in WORKLOG)

* `ame_model.py`: 1 bug — reduce mnemonic parsing (`instruction.split(".")` expected 3 parts).  Found by the first golden run; fixed.
* `compare_oracle.py`: 1 bug — the “md not written” check for gather/id negatives was vacuous (`pre = None` → `True`).  Found by auditing the negative evidence chain; fixed so that the pre-image is read from `check.c`/`case.json` and cross-checked; 20/20 negatives now have real evidence.
* `compare_oracle.py`: `--only` matching 0 cases used to print an empty summary silently; now returns 2.
* `tests/reference/test_golden.py`: 17 **hand-derivation errors in the expected values** on the first run (row/col identity index, shift direction, f16 constants from memory, forgotten dst seed, broadcast shape).  Each was re-derived from the inputs and, where disputed, recomputed with plain-int/NumPy code independent of the model.  No expectation was changed to match the model without a derivation.  This experience is why the NumPy differential and the harness mutation check were added.
* `tests/reference/check_prose_claims.py`: 3 script errors on first run (Format attribute, shift low-32-bit rule, a check written from the wrong prose).  Fixed.
* No tolerance was introduced or widened at any point; no expected value was edited to make a test pass.

---

## 7. What remains undecidable (哪些仍无法判定)

| Topic | Why undecidable with the current evidence | What would decide it |
|---|---|---|
| **Association-tree shape of the DUT** | 137 / 138 FP reduce-add cases are single-valued; the 1 non-trivial case (bf16, set `{0, 1.0, 2.0}`) returned `0` = the left-deep tree `(((a+b)+c)+d)`.  One data point is consistent with T1 but does not establish it; the spec makes it implementation-defined anyway, so it can never be a FAIL. | Phase 4: several independent non-single-valued lines per dtype (f32: `[2^24, 1, −2^24, 1]`-type), both directions. |
| **Leaf order (E3)** | No case distinguishes fixed from permuted leaf order; the wide set was never needed (0 cases “only in wide set”). | Same as above; would be INCONCLUSIVE, not FAIL. |
| **E4 row-direction** | No `.row` case has an all-(−0) row. | One `mreduceadd_row-*.all_neg_zero_row` case. |
| **Mixed-dtype md/ms1 (E5, E6)** | Every Phase-2 case has md and ms1 in the same datatype; “interpreting each in its own datatype” vs “destination domain” is indistinguishable. | New cases with md ≠ ms1 datatype (if R7 supports such tuples at all — must be probed first). |
| **`ms1 == md` aliasing** | Not constructible through the Dialect (D-032). | Raw-encoding probe — forbidden by standing rule “never hand-write machine encodings”; needs an authorised path. |
| **Canonical qNaN for datatypes not in the matrix** | Only E5M10/E8M7/E8M23 exercised. | n/a for R7 scope. |
| **Hardware behaviour** | gem5 is a model of the DUT, not silicon. | Out of scope. |
| **Buddy vs Ruyi codegen for these cases** | Out of Phase-3 scope by §18; Phase-2 evidence stands on its own (`IDENTICAL` 1255 / `DIFF_FUNC` 3). | Phase 2 report. |

---

## 8. Phase-4 entry conditions (下一阶段进入条件)

| Condition (task spec) | Status |
|---|---|
| Phase 3 gate: independent reference model exists, unit-tested, documented | **met** — `src/reference/`, `tests/reference/` (41 golden + 4 check scripts), `docs/oracle_policy.md` |
| Every Phase-2 case has an Oracle expected output saved with hashes | **met** for 1238 legal cases (`oracle_output`, `oracle_output_hash`, `input_hash`, `oracle_version`); negatives judged by contract (no spec-defined output) |
| No unresolved FAIL | **met** — 0 FAIL, 0 INCONCLUSIVE |
| Tolerance policy documented with source; no tolerance introduced to remove a FAIL | **met** — tolerance NONE for every class; source = spec makes the result a function of input bits |
| Interpretation items recorded, none silent | **met** — E1–E10 in `docs/oracle_policy.md`, D-042… in `records/decisions.md` |
| Phase-1/2 files, run dir, toolchains, old project untouched | **met** — see hash re-check below |
| Known weaknesses declared for Phase 4 to address | **met** — M1, M4, §7 (weak order-dependence inputs; E4 row gap) |

**Gate conclusion: Phase 3 passes; Phase 4 may be entered only after user confirmation (per instruction — work stops here).**

### Hash re-check of pre-existing material

| Check | Result |
|---|---|
| Old project byte-identical: `cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet` (10 525 files) | see WORKLOG entry of the final sub-task (rc recorded there) |
| Environment snapshot `records/environment_snapshot.sha256` | see WORKLOG |
| `git diff bff2e4c -- results/phase1_dtype_probe` | 0 bytes (see WORKLOG) |
| Phase-2 manifest `data/test_case_manifest.jsonl` | unmodified (`git status` clean for the file) |
| Phase-2 run dir `results/phase2_runs/r7-p2-20261207T032243Z/` | unmodified — the harness opened files read-only; no `*.words` written |

### New files and SHA-256

All Phase-3 files are listed with SHA-256 in `records/phase3_files.sha256` (generated in the final sub-task, after the last edit, before commit).

---

## 9. Commands to reproduce

```
python3 -m pytest tests/reference/test_golden.py -q                      # 41 passed
python3 tests/reference/check_ame_fp.py                                   # ALL PASS
python3 tests/reference/check_model_vs_numpy.py 20000                     # ALL PASS
python3 src/reference/compare_oracle.py --jobs 24                         # 1258 PASS
python3 tests/reference/check_harness_discrimination.py                   # ALL DETECTED
python3 tests/reference/check_prose_claims.py                             # ALL SPEC-CORRECT CLAIMS HOLD
```

All scripts are read-only with respect to Phase-1/2 material; `compare_oracle.py` writes only `data/*.phase3.*` and `results/phase3_oracle/`.
