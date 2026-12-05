#!/usr/bin/env bash
# Phase 1 dtype probe runner.
#
# For every MLIR probe under results/phase1_dtype_probe/mlir it runs each
# toolchain stage INDEPENDENTLY (a failing stage never prevents later stages
# from being attempted on whatever the earlier stages produced) and records
# the exit code of each stage into a TSV.  Nothing outside the new workspace
# is written.  No toolchain binary is modified.
#
# Stages (per probe):
#   verify    buddy-opt <mlir> -o /dev/null                         (verifier only)
#   lower     buddy-opt --lower-ame ... (same pipeline as pilot/run.sh) -> lowered.mlir
#   intrin    grep the expected llvm.riscv.ztt.<op> intrinsic in lowered.mlir
#   translate buddy-translate --buddy-to-llvmir lowered.mlir -> buddy.ll
#   buddy_llc buddy-llc buddy.ll -mattr=+m,+xame,+xame-gem5 -> buddy.s
#   ruyi_ir   new Ruyi clang -x ir -S -O2 buddy.ll  (Ruyi backend from the same .ll)
#   buddy_asm old Ruyi clang assembles buddy.s (historical route, rv64gcv_boscztt)
#   ruyi_asm  new Ruyi clang assembles ruyi.s   (self-consistency of the Ruyi route)
#   objdump   disassemble the assembled objects; count target mnemonic hits
set -u
cd "$(dirname "$0")/.."
WS=$PWD
BUDDY_BIN=${BUDDY_BIN:-/home/dw/AME_Dialect_env/buddy-v0.1.9/bin}
RUYI_NEW=/home/dw/AME_Dialect_env/ruyi-xame/build/bin
RUYI_OLD=/home/dw/AME_gem5-ztt/toolchain/install/bin
SRC=${1:-results/phase1_dtype_probe/mlir}
OUT=${2:-results/phase1_dtype_probe/run}
mkdir -p "$OUT"
TSV=$OUT/stages.tsv
printf 'probe\top\tdata_dtype\tindex_dtype\tverify_rc\tlower_rc\tintrinsic\ttranslate_rc\tbuddy_llc_rc\tbuddy_insn\truyi_ir_rc\truyi_insn\tbuddy_asm_rc\truyi_asm_rc\n' > "$TSV"
for m in "$SRC"/*.mlir; do
  b=$(basename "$m" .mlir); d=$OUT/$b; mkdir -p "$d"
  # op / dtype fields come from the generator's index (no ad-hoc parsing of the comment line)
  eval "$(python3 - "$SRC/probe_index.json" "$b" <<'PY'
import json,sys
for e in json.load(open(sys.argv[1])):
    if e["file"]==sys.argv[2]+".mlir":
        print("op=%s; dt=%s; ix=%s" % (e["op"], e["data_dtype"], e["index_dtype"] or "na")); break
PY
)"
  # ---- verify
  "$BUDDY_BIN/buddy-opt" "$m" -o /dev/null > "$d/verify.log" 2>&1; v=$?
  # ---- lower (pipeline identical to pilot/run.sh lower())
  "$BUDDY_BIN/buddy-opt" "$m" --lower-ame --expand-strided-metadata --convert-arith-to-llvm \
      --finalize-memref-to-llvm --convert-func-to-llvm=use-bare-ptr-memref-call-conv \
      --reconcile-unrealized-casts -o "$d/lowered.mlir" > "$d/lower.log" 2>&1; l=$?
  intr=NO
  if [[ $l -eq 0 && -s "$d/lowered.mlir" ]] && grep -Fq "\"llvm.riscv.ztt.${op}\"" "$d/lowered.mlir"; then intr=YES; fi
  # ---- translate
  t=NA; bllc=NA; rins=NA; rllc=NA; rinsn=NA; basm=NA; rasm=NA
  if [[ "$l" == "0" ]]; then
    "$BUDDY_BIN/buddy-translate" --buddy-to-llvmir "$d/lowered.mlir" > "$d/buddy.ll" 2> "$d/translate.log"; t=$?
  fi
  if [[ "$t" == "0" ]]; then
    timeout 120 "$BUDDY_BIN/buddy-llc" "$d/buddy.ll" -filetype=asm -mtriple=riscv64 -target-abi=lp64d \
        -mattr=+m,+xame,+xame-gem5 -o "$d/buddy.s" > "$d/buddy_llc.log" 2>&1; bllc=$?
    [[ -s "$d/buddy.s" ]] && rins=$(grep -cE "^\s*${op//./\\.}\s" "$d/buddy.s")
    # Ruyi backend from the same .ll
    # flags = historical isa/run-llvm-xame.sh (rv64gc_xame + +xame-gem5 feature)
    timeout 120 "$RUYI_NEW/clang" --target=riscv64-unknown-elf -march=rv64gc_xame \
        -Xclang -target-feature -Xclang +xame-gem5 -mabi=lp64d -mcmodel=medany \
        -O2 -Wno-override-module -x ir -S "$d/buddy.ll" -o "$d/ruyi.s" > "$d/ruyi_ir.log" 2>&1; rllc=$?
    [[ -s "$d/ruyi.s" ]] && rinsn=$(grep -cE "^\s*${op//./\\.}\s" "$d/ruyi.s")
    # assemblers
    if [[ "$bllc" == "0" ]]; then
      # Same treatment as run_manual_dialect_gem5_r7.sh: Buddy emits an
      # 'xame0p6' arch attribute that the old-Ruyi clang (boscztt spelling)
      # rejects.  Remove ONLY the .attribute 5 line from a temporary copy;
      # buddy.s itself is kept unchanged.  The -march flag is the source of
      # truth for enabled features.
      sed -E '/^[[:space:]]*\.attribute[[:space:]]+5[[:space:]]*,/d' "$d/buddy.s" > "$d/buddy.clang.s"
      timeout 60 "$RUYI_OLD/clang" --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 \
          -mabi=lp64d -c "$d/buddy.clang.s" -o "$d/buddy.o" > "$d/buddy_asm.log" 2>&1; basm=$?
    fi
    if [[ "$rllc" == "0" ]]; then
      timeout 60 "$RUYI_NEW/clang" --target=riscv64-unknown-elf -march=rv64gc_xame \
          -Xclang -target-feature -Xclang +xame-gem5 -mabi=lp64d -c "$d/ruyi.s" -o "$d/ruyi.o" > "$d/ruyi_asm.log" 2>&1; rasm=$?
    fi
  fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$b" "$op" "$dt" "$ix" "$v" "$l" "$intr" "$t" "$bllc" "${rins:-NA}" "$rllc" "${rinsn:-NA}" "$basm" "$rasm" >> "$TSV"
done
echo "done: $(($(wc -l < "$TSV")-1)) probes -> $TSV"
