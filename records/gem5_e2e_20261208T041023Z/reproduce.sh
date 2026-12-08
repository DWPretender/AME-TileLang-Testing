#!/usr/bin/env bash
# Reproduce the R7 full gem5 end-to-end acceptance (3,580 frozen cases) with a NEW run id.
#
# Every step creates a new directory; nothing existing is overwritten.  The batch
# runner (src/runner/run_phase2.py) refuses to reuse an existing run directory.
# Historical runs under results/phase2_runs and results/phase4_runs are not touched.
#
# Prerequisites (all local, no network):
#   * the R7 toolchain and gem5 environment at the absolute paths recorded in
#     records/environment_snapshot.json (verified first, below)
#   * run from the repository root:  /home/dw/AME_Dialect_verification_v2
set -euo pipefail
cd /home/dw/AME_Dialect_verification_v2

PY=/home/dw/anaconda3/envs/TileLang/bin/python3.12
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
SUITE="$PWD/results/r7-e2e-${STAMP}"
if [[ -e "$SUITE" ]]; then echo "run dir already exists: $SUITE" >&2; exit 2; fi
mkdir "$SUITE" "$SUITE/tmp"

echo "== 1. environment preflight (15 frozen tool hashes)"
sha256sum -c records/environment_snapshot.sha256 > "$SUITE/preflight-environment.log"

echo "== 2. old project baseline preflight (10,525 files; relative to /home/dw)"
(cd /home/dw && sha256sum -c AME_Dialect_verification_v2/baseline_snapshot/old_project_full.sha256 --quiet) > "$SUITE/preflight-old-project.log" 2>&1 || {
  echo "old project baseline differs; stop and report (do not continue)" >&2; exit 3; }

echo "== 3. tool versions"
{
  printf 'baseline commit: '; git rev-parse HEAD
  printf 'UTC: '; date -u --iso-8601=seconds
  uname -a
  "$PY" -B -c 'import sys,numpy; print(sys.executable, sys.version); print("NumPy", numpy.__version__)'
  /home/dw/AME_Dialect_env/buddy-v0.1.9/bin/buddy-opt --version
  /home/dw/AME_Dialect_env/ruyi-xame/build/bin/clang --version
  /home/dw/AME_gem5-ztt/toolchain/install/bin/clang --version
  /home/dw/AME_gem5-ztt/toolchain/install/bin/ld.lld --version
  /home/dw/AME_gem5-ztt/build/RISCV/gem5.opt --build-info
} > "$SUITE/tool-versions.log"

echo "== 4. full batch: 1,258 + 2,322 cases, one gem5 run per case, full Exec trace kept"
for group in phase2 phase4; do
  if [[ "$group" == phase2 ]]; then cases=tests/phase2; else cases=tests/dtype/stress_v1; fi
  cmd=("$PY" -B src/runner/run_phase2.py --cases "$cases" --run "$SUITE/$group" --jobs 24 --buddy-code-model medium --keep-exec-log)
  printf 'TMPDIR=%q ' "$SUITE/tmp" >> "$SUITE/full-commands.sh"
  printf '%q ' "${cmd[@]}" >> "$SUITE/full-commands.sh"
  printf '\n' >> "$SUITE/full-commands.sh"
  TMPDIR="$SUITE/tmp" "${cmd[@]}" > "$SUITE/$group.runner.log" 2>&1
done

echo "== 5. independent acceptance check (writes a NEW records/gem5_e2e_<stamp> directory)"
"$PY" -B scripts/check_gem5_acceptance.py --suite "$SUITE" --out "records/gem5_e2e_${STAMP}"
echo "== 6. negative controls of the checker itself (temporary copies only)"
"$PY" -B scripts/selftest_gem5_acceptance.py --suite "$SUITE" --out "records/gem5_e2e_${STAMP}/checker_negative_controls.json"
echo "done: records/gem5_e2e_${STAMP}"
