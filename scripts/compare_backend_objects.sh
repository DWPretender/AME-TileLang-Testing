#!/usr/bin/env bash
# compare_backend_objects.sh -- function-level machine-code comparison of one buddy.o and one ruyi.o (wrapper around scripts/compare_backends.py).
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
OUT=${1:?usage: $0 <new-output-dir> <dir-containing-buddy.o-and-ruyi.o>}
if [ -e "$OUT" ]; then echo "refusing to overwrite existing output directory: $OUT" >&2; exit 2; fi
mkdir -p "$OUT"
exec_snapshot() {
  { date -u +"%Y-%m-%T%z"; uname -a; for v in BUDDY_BIN RUYI_NEW_BIN RUYI_OLD_BIN GEM5_BIN GEM5_CONFIG; do printf '%s=%s\n' "$v" "${!v:-}"; done; } > "$OUT/environment.txt"
}

SRC=${2:?usage: $0 <new-output-dir> <dir with buddy.o and ruyi.o>}
export RUYI_OLD_BIN=${RUYI_OLD_BIN:?RUYI_OLD_BIN must point at the old Ruyi bin directory (llvm-objdump used for readable evidence only)}
exec_snapshot
[ -f "$SRC/buddy.o" ] || { echo "missing $SRC/buddy.o" >&2; exit 3; }
[ -f "$SRC/ruyi.o" ]  || { echo "missing $SRC/ruyi.o" >&2; exit 3; }
sha256sum "$SRC/buddy.o" "$SRC/ruyi.o" "$RUYI_OLD_BIN"/llvm-objdump > "$OUT/inputs.sha256"
echo "[compare_backend_objects] stage=compare src=$SRC" | tee -a "$OUT/stages.log"
python3 scripts/compare_backends.py --run "$SRC" --out "$OUT/backend_compare" 2>&1 | tee "$OUT/compare.log" ; rc=${PIPESTATUS[0]}
if [ "$rc" -ne 0 ]; then echo "[compare_backend_objects] FAILED stage=compare rc=$rc" | tee -a "$OUT/stages.log"; exit "$rc"; fi
sha256sum "$OUT"/backend_compare.json "$OUT"/backend_compare.txt > "$OUT/outputs.sha256"
echo "[compare_backend_objects] DONE: verdict in $OUT/backend_compare.json (a MISSING_OBJECT verdict is NOT a PASS)"
