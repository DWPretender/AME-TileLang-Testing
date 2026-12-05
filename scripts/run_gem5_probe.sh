#!/usr/bin/env bash
# Phase 1: run the dtype probes on AME-gem5 and record amestatus.UN per tuple.
#
# The compile/assemble/link/gem5 sequence and every flag are copied from the
# historical run_manual_dialect_gem5_r7.sh (pilot/run.sh lower pipeline,
# buddy-llc -mattr=+m,+xame,+xame-gem5, old-Ruyi clang -march=rv64gcv_boscztt
# -mboscztt-profile=ame-gem5, lld with $RUNTIME/link.ld, gem5 --cpu minor).
# Files read from outside the workspace are only ever opened read-only:
#   $RUNTIME/{crt0.S,runtime.c,link.ld,include}, $ISA/main.c, $ISA/trap.S,
#   $AME_GEM5/example/ame_config.py, the toolchain binaries.
# All outputs go under the new workspace.
#
# No --debug-flags: Phase 1 only needs amestatus (printed by check.c).
set -u
cd "$(dirname "$0")/.."
SRC=${1:?probe dir root (from build_gem5_probe.py)}
BUDDY_BIN=${BUDDY_BIN:-/home/dw/AME_Dialect_env/buddy-v0.1.9/bin}
LLVM_ROOT=${LLVM_ROOT:-/home/dw/AME_gem5-ztt/toolchain/install}
CLANG=$LLVM_ROOT/bin/clang
OBJDUMP=$LLVM_ROOT/bin/llvm-objdump
AME_GEM5=${AME_GEM5:-/home/dw/AME_gem5-ztt}
GEM5=${GEM5_BIN:-$AME_GEM5/build/RISCV/gem5.opt}
RUNTIME=$AME_GEM5/example/common
ISA_DIR=/home/dw/AME_Dialect_testing/isa
OUT=$SRC/out; mkdir -p "$OUT"
TSV=$OUT/gem5.tsv
printf 'probe\top\tdata_dtype\tindex_dtype\tlower\tllc\tasm\tlink\tgem5_rc\tapp_exit\tamestatus\ttrace_hit\treport\n' > "$TSV"
ZTT_TIMEOUT=${ZTT_TIMEOUT:-120}
for d in "$SRC"/*/; do
  d=${d%/}; b=$(basename "$d"); [[ -f "$d/input.with-ownership.mlir" ]] || continue
  o=$OUT/$b; mkdir -p "$o"
  op=$(python3 -c "import json,sys;[print(e['op']) for e in json.load(open('$SRC/gem5_probe_index.json')) if e['dir']=='$b']")
  dt=$(python3 -c "import json,sys;[print(e['data_dtype']) for e in json.load(open('$SRC/gem5_probe_index.json')) if e['dir']=='$b']")
  ix=$(python3 -c "import json,sys;[print(e['index_dtype'] or 'na') for e in json.load(open('$SRC/gem5_probe_index.json')) if e['dir']=='$b']")
  l=NA; llc=NA; asm=NA; lnk=NA; g=NA; st=NA; hit=NA; appx=NA
  # ---- lower (identical to pilot/run.sh)
  "$BUDDY_BIN/buddy-opt" "$d/input.with-ownership.mlir" --lower-ame --expand-strided-metadata --convert-arith-to-llvm \
      --finalize-memref-to-llvm --convert-func-to-llvm=use-bare-ptr-memref-call-conv \
      --reconcile-unrealized-casts -o "$o/lowered.mlir" > "$o/lower.log" 2>&1; l=$?
  if [[ "$l" == 0 ]]; then
    "$BUDDY_BIN/buddy-translate" --buddy-to-llvmir "$o/lowered.mlir" > "$o/buddy.ll" 2> "$o/translate.log"; t=$?
    [[ "$t" == 0 ]] && { timeout 120 "$BUDDY_BIN/buddy-llc" "$o/buddy.ll" -filetype=asm -mtriple=riscv64 -target-abi=lp64d \
        -mattr=+m,+xame,+xame-gem5 -o "$o/manual-dialect.s" > "$o/llc.log" 2>&1; llc=$?; }
  fi
  if [[ "$llc" == 0 ]]; then
    sed -E '/^[[:space:]]*\.attribute[[:space:]]+5[[:space:]]*,/d' "$o/manual-dialect.s" > "$o/manual-dialect.clang.s"
    timeout 60 "$CLANG" --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d \
        -c "$o/manual-dialect.clang.s" -o "$o/manual-dialect.o" > "$o/assemble.log" 2>&1; asm=$?
  fi
  if [[ "$asm" == 0 ]]; then
    timeout 120 "$CLANG" --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d \
        -O2 -g -Wall -Wextra -Werror -ffreestanding -fno-builtin -mcmodel=medany -fno-unwind-tables \
        -fno-asynchronous-unwind-tables -ffunction-sections -fdata-sections -fno-vectorize -fno-slp-vectorize \
        -DCASE_CUSTOM -I"$RUNTIME/include" -I"$ISA_DIR" -I"$o" \
        "$RUNTIME/crt0.S" "$RUNTIME/runtime.c" "$ISA_DIR/main.c" "$ISA_DIR/trap.S" "$d/check.c" "$o/manual-dialect.o" \
        -fuse-ld=lld -nostdlib -static -Wl,-T,"$RUNTIME/link.ld" -Wl,--gc-sections -Wl,--build-id=none \
        -o "$o/probe.elf" > "$o/link.log" 2>&1; lnk=$?
  fi
  if [[ "$lnk" == 0 ]]; then
    "$OBJDUMP" -d --mattr=+boscztt,+boscztt-ame-gem5 "$o/probe.elf" > "$o/probe.dis" 2>/dev/null
    timeout "$ZTT_TIMEOUT" "$GEM5" -d "$o/m5out" "$AME_GEM5/example/ame_config.py" --cpu minor --mem-size 128MiB \
        --cmd "$o/probe.elf" > "$o/run.log" 2>&1; g=$?
    appx=$(grep -oE 'ApplicationExit|ADP_Stopped_[A-Za-z]+' "$o/run.log" | tail -1)
    st=$(grep -oE 'AMESTATUS=0x[0-9a-f]+' "$o/run.log" | tail -1 | cut -d= -f2)
  fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$b" "$op" "$dt" "$ix" "$l" "$llc" "$asm" "$lnk" "$g" "${appx:-NA}" "${st:-NA}" "$hit" "$o" >> "$TSV"
done
echo "done: $(($(wc -l < "$TSV")-1)) -> $TSV"
