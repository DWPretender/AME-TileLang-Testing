# Oracle Comparison Policy (Phase 3)

Oracle version: `ame-oracle/1.0`  ·  Policy version: `oracle-policy/1.0`  ·  Date: 2026-12-07
Spec: RISC-V Attached Matrix Extension (Ztt) v0.6  ·  DUT: R7 (N = 4, 32 × 32-bit matrix registers)

This document is the normative description of *how* the independent Oracle
(`src/reference/ame_fp.py`, `src/reference/ame_model.py`) forms an expectation
and *how* `src/reference/compare_oracle.py` compares it with the gem5 actual
output.  Every interpretation the spec leaves open is listed as an **E-item**
with the alternative reading; nothing below is a silent assumption.

---

## 1. Separation of duties (task spec §18)

| Layer | Question answered | Evidence used |
|---|---|---|
| **Oracle** (this phase) | Is the observed semantics *correct* w.r.t. Ztt v0.6? | Only the spec text + the case inputs. Never the DUT, the Dialect, LLVM, Buddy, Ruyi or gem5 code, never a gem5 output. |
| **Buddy/Ruyi differential** (Phase 2) | Do two backends generate the same code for one IR? | Disassembly of two toolchains. |
| **gem5 run** (Phase 2) | Does the chosen ELF execute as expected in *this* simulator configuration? | gem5 stdout. |

“Both backends agree” is **not** a correctness proof.  A PASS below means
“gem5 output == Oracle expectation”; it says nothing about other backends.

---

## 2. Inputs, outputs, hashes

* Inputs are the 32-bit words in Phase-2 `case.json.inputs` (role → 16 words, row-major) plus `shift` (i64 rs1) and `chain` (chained second instruction) where present.  They are read **read-only**.
* `input_hash` = SHA-256 over `role` and the 16 words of every input role, sorted by role.
* `oracle_output` = the Oracle's expected destination register(s) as 32-bit words, saved for every legal case (1238 / 1238).  `oracle_output_hash` = SHA-256 of its JSON serialisation.
* `oracle_version` is recorded on every row (`ame_fp.ORACLE_VERSION`).
* All comparisons are on **raw bit patterns in the destination dtype**.  Nothing is widened to FP32 for comparison (task rule 5).

---

## 3. Datatype parameters (from the Phase-1/2 descriptors, Ztt §2.4.3 Table 4/5)

Decoded from the descriptor constants actually used by the probes
(`arith.constant` in the probe MLIR), not from names:

| dtype | descriptor | exp | mantissa | rounding (bits 25:22) | Inf | Denorm | NaN handling |
|---|---|---|---|---|---|---|---|
| FP16 | `0x14300110` | 5 | 10 (E5M10) | `0000` = RNE | yes | yes | canonical qNaN |
| BF16 | `0x20300110` | 8 | 7 (E8M7) | `0000` = RNE | yes | yes | canonical qNaN |
| FP32 | `0x20300120` | 8 | 23 (E8M23) | `0000` = RNE | yes | yes | canonical qNaN |
| INT32 | `0x40000020` | — | — | — | — | — | n/a (wrap mod 2^32) |
| UINT32 | `0x00000020` | — | — | — | — | — | n/a |

AME has no dynamic rounding mode (§6.2.3); the rounding mode is a property of the destination datatype, and for all three FP datatypes it is RNE.  The Oracle implements its own exact-rational RNE (`Fraction` → format grid, ties-to-even, denormals, ±Inf on overflow) — it does **not** use the host FPU for BF16 and does not go through FP32 for FP16/BF16.  The FP16 and FP32 paths were cross-validated against the host IEEE implementation and NumPy (see §8).

Packed layout (Ztt §2.3 / §2.3.2 / §2.5): with 16-bit elements a 32-bit register word `M[i] = sq0 | sq1`, elements little-endian, `sq0` = logical elements 0–15, `sq1` = 16–31.  Reduction / ID operate per square.

---

## 4. Comparison rules per instruction class

| Class | Instructions | Method | Tolerance |
|---|---|---|---|
| Pure data movement | `mcolgather.ew`, `mrowgather.ew`, `mcolid.ew`, `mrowid.ew`, `mcolshift.ew.x`, `mrowshift.ew.x`, `mcolzip.ew`, `mrowzip.ew`, `mcolunzip.ew`, `mrowunzip.ew` | `EXACT_BITWISE` on raw patterns | none |
| Integer arithmetic | `mreduceadd.{col,row}`, `mreducemax.{col,row}`, `mreducemin.{col,row}`, `m{row,col}scatadd.ew`, `m{row,col}scatmax.ew` with i32/u32 | `EXACT_BITWISE` | none |
| FP max / min / scatter-max | `mreducemax.*`, `mreducemin.*`, `m{row,col}scatmax.ew` with FP | `EXACT_BITWISE + FP_SPECIAL` | none |
| FP reduce-add | `mreduceadd.{col,row}` with FP | `FP_ASSOC_SET` (set membership, §6) | none — set membership, not a tolerance |
| Negative (unsupported tuple) | 20 cases | `AMESTATUS_ONLY` contract (§7) | n/a |

**Tolerance policy: NONE for every class.**  Source of the policy: the Ztt
definitions make each result a *function of the input bit patterns* (an exact
copy, an exact modular integer result, “selects one converted value exactly”,
or “one of the 5 association trees”), so there is no numerical error budget to
tolerate and no tolerance has a spec source.  No PyTorch / MutaKernel default
tolerance is applied (task rule 6).  No tolerance was widened at any point.

### 4.1 Integer semantics (Ztt §6.100–6.105, §6.113–6.116)

* reduce-add: the first converted element (lowest index) initialises, the remaining are consumed in **ascending index order**, wrap mod 2^32.
* reduce-max / min: first element seeds, ascending index, destination-domain comparison (signed for i32, unsigned for u32).
* scatter-add: `D[idx[i,j], j] += A[i,j]` (row) / `D[i, idx[i,j]] += A[i,j]` (col), consumed in **ascending row-major order**; the first contribution to an element reads the pre-instruction `md`, later ones read the staged result.
* scatter-max: same staging rule, comparison in the destination domain.

### 4.2 Index and shift semantics

* Index elements (Ztt §6.25): “The low 32 raw bits of each ms2 index element form an unsigned U32 value; higher element bits are ignored … The effective column index is the low log2(N) bits of that U32 value. Higher U32 bits are ignored”.  For N = 4: low 2 bits, e.g. `0xFFFFFFFF → 3`, `0x10 → 0`.  The DUT agreed on every gather/scatter case.  (A *non-integer* index datatype — `neg_fp_index` — is an unsupported tuple, §7.)
* Shift amount `c` = the low 32 bits of rs1, interpreted as a **signed** 32-bit integer.  `D[i,j] = (0 ≤ j+c < N) ? A[i,j+c] : zero` (col) / `A[i+c,j]` (row).

### 4.3 Floating-point special values (task rule 4 — compared separately)

For every FP case the harness additionally classifies each output element as
`nan / inf / zero / finite` and checks **class, sign of inf, sign of zero, and
NaN pattern** against the Oracle.  The rules implemented:

* Any NaN input (quiet or signaling) → the destination datatype's **canonical quiet NaN** (§6.2.3 ln 1314).  The Oracle emits: FP32 `0x7FC00000`, BF16 `0x7FC0`, FP16 `0x7E00`.
* Inf + (−Inf) → canonical qNaN (invalid operation).  Inf + finite → Inf.
* Overflow → ±Inf (Inf supported by all three datatypes).
* reduce-max: “a −0/+0 tie selects +0”; reduce-min: “selects −0”.  Same-sign zeros keep their sign (the rule is about a *tie*, not “max always returns +0”).
* reduce-add has **no semantic-zero term**: `[−0,−0,−0,−0] → −0`; any mixed-sign zero line → +0 (IEEE).
* Pure data movement copies raw bits: NaN payloads, sNaN and −0 are preserved unchanged.

---

## 5. Interpretation items (spec is not explicit)

| ID | Topic | Reading adopted | Alternative reading | Why adopted / how handled |
|---|---|---|---|---|
| **E1** | Canonical qNaN bit pattern | RISC-V canonical: sign 0, exp all ones, mantissa MSB only | e.g. all-ones mantissa; or “any qNaN” | Ztt names “the destination datatype's canonical quiet NaN” but gives no pattern.  Adopted from the base RISC-V NaN convention.  If the DUT produced a different qNaN pattern the case would be **FAIL** first and then investigated — never relaxed.  **Evidence:** across the 466 legal FP arithmetic cases (reduce-add/max/min, scatter-add/max) the DUT produced 0 non-canonical NaNs; every NaN it produced was f32 `0x7FC00000` / bf16 `0x7FC0` / f16 `0x7E00`.  NaNs with other payloads or sign appear only in the outputs of pure data-movement instructions, where they are copied input payloads (required by spec). |
| **E2** | `zero(Md[md])` fill for shift | All-zero bits (= +0 for FP) | datatype-defined zero with a canonical sign (§6.118 mentions “canonical zero sign” for other instructions) | Ztt §6.109 says `zero(Md[md])`; for FP the all-zero pattern is +0.  DUT agreed on all 45 shift cases. |
| **E3** | FP reduce-add association tree | 5 binary trees over 4 leaves (Catalan(3)), **fixed leaf order** k = 0..3, each node rounded to `Md[md]` | any leaf *order* as well (24 permutations × 5 trees) | §6.100: “the converted elements A_D[k,j], for k = 0 .. N-1, are the leaves of an implementation-defined association tree” — the leaf list is given in k order; only the tree shape is called implementation-defined.  The wider set is also computed; an actual that lies only in the wide set would be **INCONCLUSIVE** (never FAIL, never PASS).  Not observed in 1258 cases. |
| **E4** | “No semantic-zero term is introduced” | Confirmed meaning: the tree is built **only from the N input elements**; no `+0` is prepended/appended, so `[−0]*4 → −0` | could mean “NaN/Inf are not treated as zero” | The sentence sits in the reduce-add Operation text next to the tree definition; the `[−0]*4 → −0` consequence is the only reading with observable effect and the DUT agrees.  **Evidence (narrow):** only 3 Phase-2 cases contain an all-`(−0)` line — `mreduceadd_col-{f16,bf16,f32}.all_neg_zero` — and on all 3 the DUT returned `−0` (an implementation with a `+0` accumulator seed would return `+0`).  No `row` case has an all-`(−0)` row, and the `signed_zero` cases mix `−0` with `1.0` (absorbed), so they do not exercise this item. |
| **E5** | Source→destination conversion | Identity (md and ms1 have the same datatype in all 1258 Phase-2 cases) | conversion rounding when dtypes differ | Not exercised by Phase 2; would be a new coverpoint, out of scope. |
| **E6** | scatter-max “interpreting each in its own datatype” vs reduce-max “destination domain” | Equivalent when md/ms1 share a datatype | differ under mixed dtypes | Same situation as E5: indistinguishable in Phase-2 data.  Recorded, not assumed for future mixed-dtype cases. |
| **E7** | RNE per node in the *destination* precision | Each FP16/BF16 node is rounded on the FP16/BF16 grid directly (exact rational → grid) | accumulate in FP32 and round once | §6.100 “Every tree node adds two Md[md] values, rounds the result to Md[md]”; §6.2.3 explicitly does not override accumulation.  Verified by the one non-trivial BF16 case (set `{0, 1.0, 2.0}` recomputed independently with exact fractions). |
| **E8** | Overflow in FP reduce-add | ±Inf (Inf = 1 in all three descriptors) | saturate to max finite | Descriptor bit 21 = 1 and §6.2.3 “If the destination cannot represent a required infinity, the result saturates” — the antecedent is false here. |
| **E9** | `json_expected_match` | `N/A_NO_NUMERIC_EXPECTED_IN_PHASE2` for all 1258 cases | fabricate a numeric expected from the text | Phase-2 `case.json` carries `expected_behavior` (prose), `oracle_method`, `boundary_category` only — **0 / 1258 cases have a numeric expected output**.  The field is reported as N/A rather than invented.  The prose expectations were cross-checked by sampling (§9). |
| **E10** | Negative-case “md not written” evidence | OUT0 (the stored result SSA value) must equal the **pre-instruction md image** the probe loaded | compare with a hard-coded sentinel | The probe MLIR is always `%dst = mls.rm <mem>; %r = op %dst…; mss.rm %r, out0`.  The pre-image is read from `case.inputs.dst` (scatter) or the `out0[]` initialiser in `check.c` (others); the two must agree or the case is refused. |

---

## 6. FP_ASSOC_SET — the reduce-add rule

For each reduction line (a column for `.col`, a row for `.row`, per square) with leaves `a, b, c, d` in index order the Oracle evaluates

```
T1 = ((a+b)+c)+d      T2 = (a+(b+c))+d      T3 = a+((b+c)+d)
T4 = a+(b+(c+d))      T5 = (a+b)+(c+d)
```

with every `+` a correctly-rounded RNE addition in the destination dtype.  The
**acceptance set** `S = {T1..T5}` (duplicates removed).  Verdict:

* actual ∈ S on every line, and the line is broadcast consistently → **PASS**
* actual ∉ S but ∈ S_wide (any leaf order, E3) → **INCONCLUSIVE** (interpretation E3)
* actual ∉ S_wide → **FAIL**

When `|S| = 1` the rule degenerates to an exact comparison — that is a property
of the data, not a relaxation.  The set is computed for **all** 138 FP
reduce-add cases regardless of the Phase-2 `oracle_method` label; the Oracle
does not trust the Phase-2 classification (see §9 for what that found).

**What a PASS here does and does not prove.**  For the single case with
`|S| > 1` (`R7-mreduceadd_col-bf16.add_order_dep`, S = {0, 1.0, 2.0}) the DUT
returned `0`, i.e. the left-deep tree T1.  One case is consistent with T1 but
does not establish that the implementation always uses T1; the 137 singleton
cases cannot distinguish trees at all.  “gem5 uses T1” is therefore recorded as
an observation, not a verified property.

---

## 7. Negative cases (unsupported datatype tuple) — contract only

The 20 `legality = ILLEGAL` cases do not have an Oracle *output* (the spec
does not define a result value for a rejected tuple).  They are judged against
the acceptance contract, separately from the 1238 legal cases, and are **not
counted as “Oracle compared an expected output”**:

| check | evidence |
|---|---|
| `amestatus_is_exactly_un` | `amestatus == 0x1` (UN bit only, no other bit) |
| `out0_equals_pre_instruction_md` | OUT0 == the md image the probe loaded (E10) |
| `dst_memory_intact` | `ins_after.DST` == `case.inputs.dst` (scatter only; vacuously true for the others, recorded as such) |
| `input_integrity_flag` | the probe's own input-buffer hash check |
| `no_trap` | `trap == null` |
| `ownership_released` | acquire OK, release OK, clear-after-release true |

---

## 8. How the Oracle itself was validated (independent of Phase 2)

| Check | Independent implementation | Result |
|---|---|---|
| `tests/reference/check_ame_fp.py` | host binary32/binary16 FPU, an independent integer-arithmetic encoder for E5M10/E8M7/E8M23 | f32 add 0 / 200 000 mismatches; f16/bf16 all 131 072 finite patterns round-trip exactly; independent encoders 0 mismatches; special-value rules 0 failures |
| `tests/reference/test_golden.py` | 41 hand-derived golden samples (literal bit constants, derivation in comments) | 41 / 41 pass |
| `tests/reference/check_model_vs_numpy.py` | NumPy IEEE arithmetic; the 5 trees re-evaluated in NumPy | int 0 / 40 000, f32 0 / 20 000, f16 0 / 20 000, assoc-sets 0 / 40 000, permutations 0 / 5 000 |
| `tests/reference/check_harness_discrimination.py` | in-memory mutation of the actual output | 5 373 mutations applied, **0 undetected** (917 identity mutations skipped); 100 / 100 negative-contract violations detected |

Development note (recorded in `records/WORKLOG.md`): the first golden run had
18 failures — 1 model bug (mnemonic parsing) and 17 hand-derivation errors in
the *expected values*.  Each was resolved by re-deriving the expectation from
the inputs (and, for the disputed ones, by an independent NumPy/plain-int
recomputation), never by editing an expectation to match the model without a
derivation.  The harness itself had one bug (vacuous md check for gather/id
negatives) that was found by this scrutiny and fixed before the final run.

---

## 9. Known limitations / what this phase does not establish

1. **Phase-2 has no numeric expected output** (E9).  The Oracle is therefore the *first* numeric expectation for these 1258 cases; there is no second, historical numeric oracle to tri-disagree with.
2. **Two Phase-2 declarations are wrong.**  (a) Of the 18 cases labelled `oracle_method = FP_ASSOC_SET` (“order-dependent”) only **1** is actually order-dependent under the 5-tree analysis; 17 collapse to a single value.  Of the 120 labelled `EXACT_BITWISE`, none is non-trivial either.  (b) The 4 `same_value` zip/unzip cases carry the prose claim “[inputs identical -> outputs identical]”; per Ztt §6.28/6.29 ms1 holds the first halves and ms2 the second halves, so the outputs differ (each element interleaved with its twin) — the Oracle and the DUT agree on the spec reading.  Both are test-design-time declaration errors (labels/prose assigned without computing), not DUT defects.  Phase-2 files are not modified; the Phase-3 manifest and `records/03_oracle_validation.md` record both sides.
3. **The association-tree shape of the DUT is not determined** (§6).  One non-trivial case is not enough evidence.
4. **Mixed-dtype tuples** (E5/E6), `ms1 == md` aliasing, custom datatypes, and the unsupported-tuple behaviour beyond the 20 negatives are out of scope of the Phase-2 data and therefore **not covered** by any PASS here.
5. Every PASS is “gem5 output == Oracle” for the ELF that Phase 2 actually ran: `elf_backend = Buddy-LLVM` for 1255 cases and `Ruyi-LLVM` for 3 (D-037).  It is not a statement about hardware, and not a statement about the backend that was *not* run.
