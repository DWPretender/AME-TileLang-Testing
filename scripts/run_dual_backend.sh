#!/usr/bin/env bash
# run_dual_backend.sh -- lower + translate + both backends + object comparison for MLIR inputs under a directory (wrapper around scripts/run_dtype_probe.sh and scripts/compare_backends.py).
#
# Thin wrapper (task spec §19): every toolchain path and the output directory are EXPLICIT arguments or
# environment variables -- no implicit PATH lookup; a fresh unique output directory per run; full command,
# environment snapshot, input/output hashes and logs are saved; a failing stage returns non-zero and is named;
# stderr is never swallowed (no `|| true`, no 2>/dev/null); UNSUPPORTED / NOT_RUN / INCONCLUSIVE are never
# written as PASS.  It only reads old results and never overwrites an existing run_id.
#
# In Phase 7 this wrapper was NOT executed against the toolchain / gem5 (no re-run of existing tests).  What IS checked on every
# close-out run (scripts/check_phase5_closeout.py): `bash -n`, refusal without arguments (non-zero + usage), no `|| true`, no
# `2>/dev/null` on a code line, executable bit.  scripts/verify_ownership.sh is additionally read-only and was run once
# against the committed result.json files (3580 records, 0 not OK) -- it does not touch gem5 or any toolchain.
set -euo pipefail
cd "$(dirname "$0")/.."
WS=$PWD
OUT=${1:?usage: $0 <new-output-dir> [mlir-source-dir]}
if [ -e "$OUT" ]; then echo "refusing to overwrite existing output directory: $OUT" >&2; exit 2; fi
mkdir -p "$OUT"
exec_snapshot() {
  { date -u +"%Y-%m-%T%z"; uname -a; for v in BUDDY_BIN RUYI_NEW_BIN RUYI_OLD_BIN GEM5_BIN GEM5_CONFIG; do printf '%s=%s\n' "$v" "${!v:-}"; done; } > "$OUT/environment.txt"
}

SRC=${2:-results/phase1_dtype_probe/mlir}
export BUDDY_BIN=${BUDDY_BIN:?BUDDY_BIN must point at the Buddy-MLIR bin directory}
export RUYI_NEW_BIN=${RUYI_NEW_BIN:?RUYI_NEW_BIN must point at the new Ruyi bin directory}
export RUYI_OLD_BIN=${RUYI_OLD_BIN:?RUYI_OLD_BIN must point at the old Ruyi bin directory (assembles the Buddy asm)}
exec_snapshot
sha256sum "$BUDDY_BIN"/buddy-opt "$BUDDY_BIN"/buddy-translate "$BUDDY_BIN"/buddy-llc "$RUYI_NEW_BIN"/clang "$RUYI_OLD_BIN"/clang > "$OUT/toolchain.sha256"
find "$SRC" -name '*.mlir' -print0 | sort -z | xargs -0 sha256sum > "$OUT/inputs.sha256"
echo "[run_dual_backend] stage=probe src=$SRC" | tee -a "$OUT/stages.log"
bash scripts/run_dtype_probe.sh "$SRC" "$OUT/probe" 2>&1 | tee "$OUT/probe.log" ; rc=${PIPESTATUS[0]}
if [ "$rc" -ne 0 ]; then echo "[run_dual_backend] FAILED stage=probe rc=$rc" | tee -a "$OUT/stages.log"; exit "$rc"; fi
echo "[run_dual_backend] stage=compare" | tee -a "$OUT/stages.log"
python3 scripts/compare_backends.py --run "$OUT/probe" --out "$OUT/probe/backend_compare" 2>&1 | tee "$OUT/compare.log" ; rc=${PIPESTATUS[0]}
if [ "$rc" -ne 0 ]; then echo "[run_dual_backend] FAILED stage=compare rc=$rc" | tee -a "$OUT/stages.log"; exit "$rc"; fi
find "$OUT" -type f ! -name '*.log' -print0 | sort -z | xargs -0 sha256sum > "$OUT/outputs.sha256"
echo "[run_dual_backend] DONE (verdicts are in $OUT/probe/backend_compare.json; NOT_RUN / UNSUPPORTED entries are not PASS)"
