#!/usr/bin/env bash
# Reproduce the real §19 (task spec v1.1) entry-point smoke runs with a NEW run id.
#
# These are the only runs in this acceptance in which a Ruyi-built ELF executes on
# gem5.  They are reported separately and are NOT part of the 3,580-case batch
# (the batch executes one ELF per case: the Buddy object; the Ruyi object is
# compiled from the same .ll and compared, never run).
#
#   run_dual_backend.sh        : MLIR -> one shared .ll -> Buddy object + Ruyi object, function-level compare
#   run_ruyi_gem5.sh           : the SAME shared .ll -> Ruyi asm -> object -> link -> gem5 (Ruyi ELF)
#   compare_backend_objects.sh : the standalone single-pair archive comparison entry point
#
# Run from the repository root after reproduce.sh (which defines nothing here; this
# script is self-contained).  Nothing existing is overwritten.
set -euo pipefail
cd /home/dw/AME_Dialect_verification_v2

STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
SUITE="$PWD/results/r7-e2e-${STAMP}-smoke"
if [[ -e "$SUITE" ]]; then echo "run dir already exists: $SUITE" >&2; exit 2; fi
mkdir -p "$SUITE/mlir"

# §19 wrappers take the tool locations from the environment (spec: no hidden defaults).
export BUDDY_BIN=/home/dw/AME_Dialect_env/buddy-v0.1.9/bin
export RUYI_NEW_BIN=/home/dw/AME_Dialect_env/ruyi-xame/build/bin
export RUYI_OLD_BIN=/home/dw/AME_gem5-ztt/toolchain/install/bin
export GEM5_BIN=/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt
export GEM5_CONFIG=/home/dw/AME_gem5-ztt/example/ame_config.py
export RUNTIME_GLUE_DIR=/home/dw/AME_gem5-ztt/example/common
export ISA_DIR=/home/dw/AME_Dialect_testing/isa

# The three smoke cases: the historical Buddy link failure (shift), a BF16 reduce-add, a negative gather.
declare -A SRC=(
  [R7-mcolgather_ew-i32.neg_idxdt_i16]=tests/phase2/cases/gather_id_shift/R7-mcolgather_ew-i32.neg_idxdt_i16
  [R7-mcolshift_ew_x-i32.random0]=tests/phase2/cases/gather_id_shift/R7-mcolshift_ew_x-i32.random0
  [R7P4-mreduceadd_col-bf16.all_negative]=tests/dtype/stress_v1/cases/reduction/R7P4-mreduceadd_col-bf16.all_negative
)
for cid in "${!SRC[@]}"; do
  cp "${SRC[$cid]}/input.with-ownership.mlir" "$SUITE/mlir/$cid.mlir"      # copies; the frozen inputs are read only
done

{
  echo "scripts/run_dual_backend.sh $SUITE-dual $SUITE/mlir"
  scripts/run_dual_backend.sh "$SUITE-dual" "$SUITE/mlir"
  for cid in R7-mcolgather_ew-i32.neg_idxdt_i16 R7-mcolshift_ew_x-i32.random0 R7P4-mreduceadd_col-bf16.all_negative; do
    echo "scripts/run_ruyi_gem5.sh $SUITE-ruyi-$cid $SUITE-dual/cases/$cid/buddy.ll ${SRC[$cid]}"
    scripts/run_ruyi_gem5.sh "$SUITE-ruyi-$cid" "$SUITE-dual/cases/$cid/buddy.ll" "${SRC[$cid]}"
  done
  echo "scripts/compare_backend_objects.sh $SUITE-compare $SUITE-dual/cases/R7-mcolshift_ew_x-i32.random0"
  scripts/compare_backend_objects.sh "$SUITE-compare" "$SUITE-dual/cases/R7-mcolshift_ew_x-i32.random0"
} > "$SUITE/smoke.log" 2>&1

echo "done: $SUITE-dual, $SUITE-ruyi-*, $SUITE-compare"
echo "NOTE: run_ruyi_gem5.sh reports GEM5_EXIT_0, which is a process status, not an Oracle PASS."
echo "      The independent verdict (ownership, trace PC, Oracle) is produced by check_gem5_acceptance.py"
echo "      from a 'smoke/cases.json' + 'smoke/mlir' directory inside a batch suite (see smoke-commands.sh)."
