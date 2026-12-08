#!/usr/bin/env bash
# run_ruyi_gem5.sh -- compile ONE buddy.ll with the new Ruyi backend, assemble, link against the runtime glue and run the ELF on gem5 (Ruyi object on gem5).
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
OUT=${1:?usage: $0 <new-output-dir> <buddy.ll> [case-dir-with-check.c]}
if [ -e "$OUT" ]; then echo "refusing to overwrite existing output directory: $OUT" >&2; exit 2; fi
mkdir -p "$OUT"
exec_snapshot() {
  { date -u +"%Y-%m-%T%z"; uname -a; for v in BUDDY_BIN RUYI_NEW_BIN RUYI_OLD_BIN GEM5_BIN GEM5_CONFIG; do printf '%s=%s\n' "$v" "${!v:-}"; done; } > "$OUT/environment.txt"
}

LL=${2:?usage: $0 <new-output-dir> <buddy.ll> [case-dir]}
CASE=${3:?case directory (check.c / inputs.json) is required: $0 <new-output-dir> <buddy.ll> <case-dir>}
export RUYI_NEW_BIN=${RUYI_NEW_BIN:?RUYI_NEW_BIN must point at the new Ruyi bin directory}
export RUYI_OLD_BIN=${RUYI_OLD_BIN:?RUYI_OLD_BIN must point at the old Ruyi bin directory (linker + runtime glue toolchain)}
export GEM5_BIN=${GEM5_BIN:?GEM5_BIN must point at gem5.opt}
export GEM5_CONFIG=${GEM5_CONFIG:?GEM5_CONFIG must point at the gem5 config .py}
GLUE=${RUNTIME_GLUE_DIR:?RUNTIME_GLUE_DIR must point at the directory holding crt0.S runtime.c link.ld}
exec_snapshot
sha256sum "$LL" "$RUYI_NEW_BIN"/clang "$RUYI_OLD_BIN"/clang "$GEM5_BIN" "$GEM5_CONFIG" > "$OUT/inputs.sha256"
run_stage() { # name, command...
  local name=$1; shift
  echo "[run_ruyi_gem5] stage=$name: $*" | tee -a "$OUT/stages.log"
  ( "$@" ) > "$OUT/$name.log" 2>&1 ; local rc=$?
  if [ "$rc" -ne 0 ]; then echo "[run_ruyi_gem5] FAILED stage=$name rc=$rc (see $OUT/$name.log)" | tee -a "$OUT/stages.log"; exit "$rc"; fi
}
run_stage ruyi_ir   "$RUYI_NEW_BIN"/clang --target=riscv64-unknown-elf -march=rv64gc_xame -Xclang -target-feature -Xclang +xame-gem5 -mabi=lp64d -mcmodel=medany -O2 -Wno-override-module -x ir -S "$LL" -o "$OUT/ruyi.s"
run_stage ruyi_asm  "$RUYI_NEW_BIN"/clang --target=riscv64-unknown-elf -march=rv64gc_xame -Xclang -target-feature -Xclang +xame-gem5 -mabi=lp64d "$OUT/ruyi.s" -c -o "$OUT/ruyi.o"
run_stage link      "$RUYI_OLD_BIN"/clang -O2 -g -Wall -Wextra -Werror -ffreestanding -fno-builtin -mcmodel=medany -fno-unwind-tables -fno-asynchronous-unwind-tables -ffunction-sections -fdata-sections -fno-vectorize -fno-slp-vectorize -DCASE_CUSTOM -I"$GLUE/../include" -I"$GLUE" "$GLUE/crt0.S" "$GLUE/runtime.c" "$CASE/check.c" "$OUT/ruyi.o" -T"$GLUE/link.ld" -nostdlib -o "$OUT/probe.elf"
run_stage gem5      "$GEM5_BIN" -d "$OUT/m5out" --debug-flags=Exec --debug-file=exec.log "$GEM5_CONFIG" --cpu minor --mem-size 128MiB --cmd "$OUT/probe.elf"
sha256sum "$OUT"/ruyi.o "$OUT"/probe.elf > "$OUT/outputs.sha256"
echo "[run_ruyi_gem5] DONE: gem5 exit status is in $OUT/gem5.log; the ELF ran on gem5 with the Ruyi object -- oracle judgement is NOT done here"
