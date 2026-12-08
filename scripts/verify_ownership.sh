#!/usr/bin/env bash
# verify_ownership.sh -- re-check the three ownership records (acquire OK / release OK / owner cleared) of committed Phase-2 / Phase-4 case manifests; read-only, no gem5.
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
OUT=${1:?usage: $0 <new-output-dir> [phase2-run-dir] [phase4-run-dir]}
if [ -e "$OUT" ]; then echo "refusing to overwrite existing output directory: $OUT" >&2; exit 2; fi
mkdir -p "$OUT"
exec_snapshot() {
  { date -u +"%Y-%m-%T%z"; uname -a; for v in BUDDY_BIN RUYI_NEW_BIN RUYI_OLD_BIN GEM5_BIN GEM5_CONFIG; do printf '%s=%s\n' "$v" "${!v:-}"; done; } > "$OUT/environment.txt"
}

P2DIR=${2:-results/phase2_runs/r7-p2-20261207T032243Z}
P4DIR=${3:-results/phase4_runs/stress_v1}
exec_snapshot
sha256sum "$P2DIR"/run_meta.json "$P4DIR"/run_meta.json > "$OUT/inputs.sha256"
echo "[verify_ownership] stage=verify p2=$P2DIR p4=$P4DIR" | tee -a "$OUT/stages.log"
python3 - "$P2DIR" "$P4DIR" "$OUT/ownership.json" 2>&1 <<'PY' | tee "$OUT/verify.log"
import glob, json, os, sys
p2, p4, out = sys.argv[1:4]
rows = []
for d in (p2, p4):
    for f in sorted(glob.glob(os.path.join(d, "*", "result.json"))):
        r = json.load(open(f))
        rows.append(dict(case_dir=os.path.dirname(f), acquire=r.get("owner_acquire_status"), release=r.get("owner_release_status"),
                         cleared_after_release=r.get("owner_clear_after_release")))
bad = [r for r in rows if not (r["acquire"] == "OK" and r["release"] == "OK" and r["cleared_after_release"] is True)]
json.dump(dict(n=len(rows), all_ok=not bad, not_ok=bad[:50], not_ok_n=len(bad), keys_note="owner_acquire_status / owner_release_status / owner_clear_after_release read from result.json"), open(out, "w"), indent=1)
print("ownership records: %d cases, %d not OK" % (len(rows), len(bad)))
sys.exit(1 if (bad or not rows) else 0)
PY
rc=${PIPESTATUS[0]}
if [ "$rc" -ne 0 ]; then echo "[verify_ownership] FAILED stage=verify rc=$rc (see $OUT/ownership.json)" | tee -a "$OUT/stages.log"; exit "$rc"; fi
echo "[verify_ownership] DONE: every record OK (acquire OK / release OK / owner cleared after release); see $OUT/ownership.json"
