#!/usr/bin/env bash
# Unified R7 case matrix.
#
# One JSON case -> every (route, Buddy version) cell -> one comparison table.
#
#   route A   "direct"  : isa/run-llvm.sh        (assembly template, no Buddy)
#   route C   "buddy"   : ame/gen_case.py -> Buddy (--lower-ame, buddy-llc)
#                         -> AME_llvm clang harness -> gem5
#
# The JSON is the only input. Routes never see each other's artefacts. The
# 16-word result of every cell is compared against the JSON expectation and
# against the other cells of the same case, so the table answers two questions
# per case:
#   * does each cell match the independently hand-computed expectation?
#   * do the routes / Buddy versions agree with each other?
#
# Existing scripts and case files are not modified.
set -uo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AME_GEM5="${AME_GEM5:-$HOME/AME_gem5-ztt}"
LLVM_ROOT="${LLVM_ROOT:-$AME_GEM5/toolchain/install}"
GEM5_BIN="${GEM5_BIN:-$AME_GEM5/build/RISCV/gem5.opt}"
RUNTIME="$AME_GEM5/example/common"
CASE_ROOT="${UNIFIED_CASE_ROOT:-$PROJECT_ROOT/Unified_R7_Cases}"
RESULTS_ROOT="${UNIFIED_RESULTS:-$PROJECT_ROOT/results/unified-r7}"
ZTT_TIMEOUT="${ZTT_TIMEOUT:-60s}"
export AME_GEM5 LLVM_ROOT GEM5_BIN ZTT_TIMEOUT

# Buddy versions under test. Each must be a directory with buddy-opt,
# buddy-translate and buddy-llc. Override with UNIFIED_BUDDY="tag=dir tag=dir".
BUDDY_VERSIONS="${UNIFIED_BUDDY:-v0.1.8=$HOME/AME_Dialect_env/buddy-v0.1.8/bin v0.1.9=$HOME/AME_Dialect_env/buddy-v0.1.9/bin}"

# Routes under test. Override with UNIFIED_ROUTES="direct buddy".
ROUTES="${UNIFIED_ROUTES:-direct buddy}"

usage() {
    cat >&2 <<'HELP'
./run_unified_r7.sh                       # all 20 base + 21 variation cases
./run_unified_r7.sh base                  # 20 base cases
./run_unified_r7.sh variation             # 21 variation cases
./run_unified_r7.sh path/to/case.json ... # explicit cases
HELP
    exit 2
}

fail_setup() { echo "[FAIL] $*" >&2; exit 2; }

for f in "$PROJECT_ROOT/isa/run-llvm.sh" "$PROJECT_ROOT/ame/run.sh" "$PROJECT_ROOT/ame/gen_case.py" \
    "$LLVM_ROOT/bin/clang" "$LLVM_ROOT/bin/llvm-objdump" "$GEM5_BIN" "$RUNTIME/crt0.S" "$AME_GEM5/example/ame_config.py"; do
    [[ -e "$f" ]] || fail_setup "Missing required file/tool: $f"
done
for cmd in python3 timeout awk column; do
    command -v "$cmd" >/dev/null 2>&1 || fail_setup "$cmd not found"
done
command -v readelf >/dev/null 2>&1 || fail_setup "readelf not found (needed by route A)"
export RISCV_PREFIX="${RISCV_PREFIX:-$HOME/toolchains/riscv-gcc/bin/riscv-none-elf-}"
[[ -x "${RISCV_PREFIX}readelf" ]] || fail_setup "readelf not found at RISCV_PREFIX=$RISCV_PREFIX"

# Expand the case list.
declare -a CASES=()
if (( $# == 0 )); then
    while IFS= read -r f; do CASES+=("$f"); done < <(ls "$CASE_ROOT"/base/*.json "$CASE_ROOT"/variation/*.json | sort)
elif [[ $# == 1 && -d "$CASE_ROOT/$1" ]]; then
    while IFS= read -r f; do CASES+=("$f"); done < <(ls "$CASE_ROOT/$1"/*.json | sort)
else
    for c in "$@"; do [[ -f "$c" ]] || fail_setup "Case not found: $c"; CASES+=("$c"); done
fi
(( ${#CASES[@]} > 0 )) || fail_setup "No cases selected"

STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/$STAMP"
mkdir -p "$BATCH_DIR" || fail_setup "Cannot create $BATCH_DIR"
SUMMARY="$BATCH_DIR/summary.tsv"
MATRIX="$BATCH_DIR/matrix.tsv"
printf 'CASE\tGROUP\tINSTRUCTION\tROUTE\tBUDDY\tSTATUS\tWORDS_OK\tWORD_MISMATCHES\tSTATUS_CSR\tTARGET_PC\tARTIFACT_DIR\n' > "$SUMMARY"

echo "Results: $BATCH_DIR"
echo "Buddy:   $BUDDY_VERSIONS"
echo "Routes:  $ROUTES"
echo "Cases:   ${#CASES[@]}"

# ---------------------------------------------------------------------------
# Route A: direct instruction. Reuses isa/run-llvm.sh unchanged; it prints the
# artifact directory and leaves actual.txt / target.log / run.log there.
run_direct() {
    local json="$1" out="$2"
    local log="$out/driver.log"
    if ! ZTT_RESULTS="$out" bash "$PROJECT_ROOT/isa/run-llvm.sh" case "$json" >"$log" 2>&1; then
        echo "DIRECT_DRIVER_FAIL"
        return 1
    fi
    local art
    art=$(sed -n 's/^Artifacts: //p' "$log" | head -1)
    [[ -n "$art" && -d "$art" ]] || { echo "DIRECT_NO_ARTIFACTS"; return 1; }
    # Flatten: copy the pieces the matrix needs, keep the artifact dir itself too.
    cp "$art/actual.txt" "$out/actual.txt" 2>/dev/null
    cp "$art/run.log" "$out/run.log" 2>/dev/null
    cp "$art/probe.dis" "$out/probe.dis" 2>/dev/null
    # isa/run-llvm.sh does not write target.log; recover the target address from
    # the disassembly of the linked ELF instead.
    local target
    target=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["instruction"])' "$json")
    # The direct route emits the target as a raw .word, so objdump prints the
    # encoding instead of a mnemonic; the target PC is the instruction that
    # follows the <ztt_target> label.
    {
        printf 'Target address: '
        awk '/<ztt_target>:/ { getline; sub(/:$/, "", $1); print "0x" $1; exit }' "$art/probe.dis" 2>/dev/null
    } > "$out/target.log"
    {
        printf 'Target address: '
        awk '/<ztt_target>:/ { getline; sub(/:$/, "", $1); print "0x" $1; exit }' "$art/probe.dis"
        [[ -f "$art/m5out/exec.log" ]] && grep -F "ztt_$(echo "$target" | tr '.' '_')" "$art/m5out/exec.log" | head -1 || true
    } > "$out/target.log"
    echo "$art" > "$out/artifact_dir.txt"
    grep -Fxq 'PASS case' "$out/run.log" && echo PASS || echo GUEST_FAIL
}

# ---------------------------------------------------------------------------
# Route C: JSON -> gen_case.py -> Buddy -> AME_llvm clang -> gem5.
# Mirrors ame/run.sh (lower/build/simulate) but (a) takes BUDDY_BIN per cell and
# (b) uses the AME_llvm clang used by route A so the harness toolchain is the
# same for both routes.
run_buddy() {
    local json="$1" out="$2" buddy_bin="$3"
    local features=+m,+f,+d,+xame,+xame-gem5
    local cflags=(--target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5
                  -mabi=lp64d -mcmodel=medany -O2 -ffreestanding -fno-builtin
                  -ffunction-sections -fdata-sections -fno-vectorize -fno-slp-vectorize
                  -Wall -Wextra -Werror -nostdlib -c)
    local clang="$LLVM_ROOT/bin/clang"
    local target
    target=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["instruction"])' "$json")

    cp "$json" "$out/case.json"
    PYTHONDONTWRITEBYTECODE=1 python3 "$PROJECT_ROOT/ame/gen_case.py" "$out/case.json" "$out" >"$out/gen.log" 2>&1 \
        || { echo "GEN_FAIL"; return 1; }

    "$buddy_bin/buddy-opt" "$out/case.mlir" \
        --lower-ame --convert-scf-to-cf --convert-cf-to-llvm \
        --convert-arith-to-llvm --convert-func-to-llvm \
        --reconcile-unrealized-casts -o "$out/lowered.mlir" >"$out/lower.log" 2>&1 \
        || { echo "LOWER_FAIL"; return 1; }
    "$buddy_bin/buddy-translate" --buddy-to-llvmir "$out/lowered.mlir" -o "$out/buddy.ll" >"$out/translate.log" 2>&1
    local rc=$?
    (( rc == 0 )) || { [[ $rc -gt 128 ]] && echo "TRANSLATE_SIGNAL_$((rc-128))" || echo "TRANSLATE_FAIL"; return 1; }
    grep -oE '@llvm\.riscv\.ztt\.[a-z0-9.]+' "$out/buddy.ll" | sort -u > "$out/intrinsics.txt"
    grep -qF "@llvm.riscv.ztt.$target" "$out/intrinsics.txt" || { echo "INTRINSIC_MISSING"; return 1; }

    (
        ulimit -c 0
        timeout 60s "$buddy_bin/buddy-llc" "$out/buddy.ll" -mtriple=riscv64 -mattr="$features" \
            -target-abi=lp64d -filetype=asm -o "$out/ame_case.s" >"$out/llc.log" 2>&1
    )
    rc=$?
    (( rc == 0 )) && [[ -s "$out/ame_case.s" ]] || { [[ $rc -gt 128 ]] && echo "LLC_SIGNAL_$((rc-128))" || echo "LLC_FAIL"; return 1; }

    # Buddy emits .attribute 5 with its own extension spelling (xame); the AME
    # Clang assembler only knows boscztt. Strip that one metadata line from a
    # temporary copy (same workaround as run_manual_dialect_gem5_r7.sh).
    if grep -Eq '^[[:space:]]*\.attribute[[:space:]]+5[[:space:]]*,' "$out/ame_case.s"; then
        sed -E '/^[[:space:]]*\.attribute[[:space:]]+5[[:space:]]*,/d' "$out/ame_case.s" > "$out/ame_case.clang.s"
        echo "attribute5_stripped=1" > "$out/attribute5.txt"
    else
        cp "$out/ame_case.s" "$out/ame_case.clang.s"
        echo "attribute5_stripped=0" > "$out/attribute5.txt"
    fi

    local asmflags=(--target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d -c)
    {
        "$clang" "${asmflags[@]}" -c "$out/ame_case.clang.s" -o "$out/ame_case.o"
        "$clang" "${asmflags[@]}" -I"$RUNTIME/include" "$RUNTIME/crt0.S" -o "$out/crt0.o"
        "$clang" "${cflags[@]}" -I"$RUNTIME/include" "$RUNTIME/runtime.c" -o "$out/runtime.o"
        "$clang" "${cflags[@]}" -I"$RUNTIME/include" -I"$out" -I"$PROJECT_ROOT/ame" -I"$PROJECT_ROOT/isa" \
            "$PROJECT_ROOT/ame/main.c" -o "$out/main.o"
        "$LLVM_ROOT/bin/ld.lld" -m elf64lriscv --static -nostdlib -T "$RUNTIME/link.ld" \
            --gc-sections --build-id=none -o "$out/program.elf" \
            "$out/crt0.o" "$out/runtime.o" "$out/main.o" "$out/ame_case.o"
        "$LLVM_ROOT/bin/llvm-objdump" -d --mattr=+boscztt,+boscztt-ame-gem5 "$out/program.elf" > "$out/program.dis"
    } >"$out/build.log" 2>&1 || { echo "BUILD_FAIL"; return 1; }

    awk '$0 ~ "<ame_case>:" { inside = 1; next }
         inside && /^[0-9a-f]+ <.*>:$/ { inside = 0 }
         inside && /^[0-9a-f]+:/ { print }' "$out/program.dis" > "$out/ame_case.dis"
    grep -E "[[:space:]]${target//./\\.}([[:space:]]|\$)" "$out/ame_case.dis" > "$out/target-lines.txt" || true
    if [[ $(wc -l < "$out/target-lines.txt") -ne 1 ]]; then
        echo "TARGET_COUNT=$(wc -l < "$out/target-lines.txt")"
        return 1
    fi
    awk '{ sub(/:$/, "", $1); print "0x" $1 }' "$out/target-lines.txt" > "$out/target-pc.txt"

    local cmdline pc
    cmdline="$(python3 -c 'import shlex,sys; print(shlex.quote(sys.argv[1]))' "$out/program.elf")"
    pc=$(cat "$out/target-pc.txt")
    timeout "$ZTT_TIMEOUT" "$GEM5_BIN" -d "$out/m5out" --debug-flags=Exec --debug-file=exec.log \
        "$AME_GEM5/example/ame_config.py" --cpu minor --mem-size 128MiB --cmd "$cmdline" >"$out/run.log" 2>&1
    local gem5_rc=$?
    sed -n 's/^ACTUAL //p' "$out/run.log" > "$out/actual.txt"
    {
        printf 'Target address: %s\n' "$pc"
        [[ -f "$out/m5out/exec.log" ]] && grep -E "[[:space:]]${pc}[[:space:]]" "$out/m5out/exec.log" | grep -F "ztt_$(echo "$target" | tr '.' '_')" || true
    } > "$out/target.log"
    if (( gem5_rc != 0 )); then echo "GEM5_FAIL_$gem5_rc"; return 1; fi
    grep -Fxq 'PASS case' "$out/run.log" || { echo GUEST_FAIL; return 1; }
    grep -q 'ztt_' "$out/target.log" || { echo "NO_TARGET_EXEC"; return 1; }
    echo PASS
}

# ---------------------------------------------------------------------------
# Parse actual.txt (lines "ACTUAL m0 a b c ..." or "m0 a b ...") into
# "reg:word,word,..." for comparison. Returns non-zero if a register is missing.
actual_words() {
    python3 - "$1" <<'PY'
import re, sys, pathlib
text = pathlib.Path(sys.argv[1]).read_text() if pathlib.Path(sys.argv[1]).exists() else ""
out = {}
for line in text.splitlines():
    m = re.match(r"\s*(?:ACTUAL\s+)?(m\d+|a\d+|amestatus)\s*[:=]?\s*(.*)$", line)
    if not m: continue
    vals = re.findall(r"0x[0-9a-fA-F]+|(?<![\w])[0-9]+", m.group(2))
    out[m.group(1)] = [int(v, 16) if v.lower().startswith("0x") else int(v, 10) & 0xffffffff for v in vals]
if not out: sys.exit(1)
print("\n".join(f"{k}:{','.join(str(v & 0xffffffff) for v in vs)}" for k, vs in sorted(out.items())))
PY
}

# Compare one cell against the JSON expectation. Prints "ok" or a description.
judge() {
    local json="$1" actual="$2"
    python3 - "$json" "$actual" <<'PY'
import json, re, sys, pathlib
case = json.loads(pathlib.Path(sys.argv[1]).read_text())
text = pathlib.Path(sys.argv[2]).read_text() if pathlib.Path(sys.argv[2]).exists() else ""
got = {}
for line in text.splitlines():
    m = re.match(r"\s*(?:ACTUAL\s+)?(m\d+|a\d+|amestatus)\s*[:=]?\s*(.*)$", line)
    if not m: continue
    vals = re.findall(r"0x[0-9a-fA-F]+|(?<![\w])[0-9]+", m.group(2))
    got[m.group(1)] = [int(v, 16) if v.lower().startswith("0x") else int(v, 10) & 0xffffffff for v in vals]
if not got:
    print("NO_ACTUAL"); sys.exit(0)
mism = 0; total = 0
for reg, want in case.get("expect", {}).items():
    if reg == "amestatus": continue
    w = [x & 0xffffffff for x in want]
    g = got.get(reg)
    total += len(w)
    if g is None:
        mism += len(w); continue
    if len(g) < len(w): g = (g + [0]*len(w))[:len(w)]
    mism += sum(1 for a, b in zip(g, w) if a != b)
status = case.get("expect", {}).get("amestatus", 0)
st_ok = 1
if "amestatus" in got:
    st_ok = int(int(got["amestatus"][0]) == (status & 0xffffffffffffffff))
print(f"words={total} mism={mism} status_ok={st_ok}")
PY
}

# ---------------------------------------------------------------------------
index=0
for json in "${CASES[@]}"; do
    index=$((index + 1))
    cname="$(basename "$json" .json)"
    group="explicit"
    [[ "$json" == *"/base/"* ]] && group="base"
    [[ "$json" == *"/variation/"* ]] && group="variation"
    instruction=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["instruction"])' "$json")
    echo "------------------------------------------------------------"
    printf '[%02d/%02d] %s  (%s, %s)\n' "$index" "${#CASES[@]}" "$cname" "$group" "$instruction"

    declare -A cell_status=() cell_actual=() cell_pc=() cell_art=()
    for route in $ROUTES; do
        if [[ "$route" == direct ]]; then
            versions="-"
        else
            versions="$BUDDY_VERSIONS"
        fi
        for v in $versions; do
            suffix=""
            if [[ "$route" == direct ]]; then
                vtag="-"; vdir="-"
            else
                vtag="${v%%=*}"; vdir="${v#*=}"
                suffix=".$vtag"
                [[ -x "$vdir/buddy-opt" ]] || fail_setup "buddy-opt not found in $vdir"
            fi
            cell="$BATCH_DIR/$(printf '%02d' "$index").$cname/$route$suffix"
            mkdir -p "$cell"
            printf '  %-6s %-7s ' "$route" "$vtag"
            status=$(run_"$route" "$json" "$cell" "$vdir" 2>"$cell/stderr.log")
            if [[ "$status" == PASS ]] && [[ -s "$cell/actual.txt" ]]; then
                verdict=$(judge "$json" "$cell/actual.txt")
                mism=$(sed -n 's/.*mism=\([0-9]*\).*/\1/p' <<<"$verdict")
                stok=$(sed -n 's/.*status_ok=\([01]\).*/\1/p' <<<"$verdict")
                words=$(sed -n 's/.*words=\([0-9]*\).*/\1/p' <<<"$verdict")
                if [[ "$mism" == 0 && "$stok" == 1 ]]; then
                    status=PASS
                else
                    status=MISMATCH
                fi
            else
                words=-; mism=-; stok=-
            fi
            pc=$(sed -n 's/^Target address: //p' "$cell/target.log" 2>/dev/null | head -1)
            art=$(cat "$cell/artifact_dir.txt" 2>/dev/null || echo "$cell")
            cell_status[$route$suffix]="$status"
            cell_actual[$route$suffix]="$cell/actual.txt"
            cell_pc[$route$suffix]="${pc:--}"
            cell_art[$route$suffix]="$art"
            printf '%s  (words=%s mism=%s status_ok=%s) pc=%s\n' "-> $status" "$words" "$mism" "$stok" "${pc:--}"
            printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
                "$cname" "$group" "$instruction" "$route" "$vtag" "$status" "$words" "$mism" "$stok" "${pc:--}" "$art" >> "$SUMMARY"
            [[ "$status" == PASS ]] || tail -15 "$cell/stderr.log" "$cell/run.log" 2>/dev/null | sed 's/^/        /'
        done
    done

    # Cross-cell agreement on the 16-word results.
    printf '%s\t%s' "$cname" "$instruction" >> "$MATRIX"
    keys=(${!cell_actual[@]})
    agree="n/a"
    if (( ${#keys[@]} >= 2 )); then
        agree="AGREE"; ref=""
        for k in "${keys[@]}"; do
            [[ -s "${cell_actual[$k]}" ]] || { agree="PARTIAL"; break; }
            cur=$(actual_words "${cell_actual[$k]}")
            if [[ -z "$ref" ]]; then ref="$cur"; elif [[ "$cur" != "$ref" ]]; then agree="DISAGREE"; fi
        done
    fi
    for k in "${!cell_status[@]}"; do printf '\t%s=%s' "$k" "${cell_status[$k]}"; done >> "$MATRIX"
    printf '\t%s\n' "$agree" >> "$MATRIX"
    echo "  cross-cell: $agree"
done

echo "============================================================"
echo " UNIFIED R7 MATRIX"
echo "============================================================"
echo "Cells per case: $(awk -F'\t' 'NR>1{print $1}' "$SUMMARY" | sort | uniq -c | awk '{print $1}' | sort -u | tr '\n' ' ')"
awk -F'\t' 'NR>1{o[$6]++} END{for(k in o) printf "%s=%d ",k,o[k]; print ""}' "$SUMMARY" | sed 's/^/Status counts: /'
echo "Agreement: $(awk -F'\t' '{print $NF}' "$MATRIX" | sort | uniq -c | tr '\n' ' ')"
echo "Summary: $SUMMARY"
echo "Matrix:  $MATRIX"
echo "============================================================"
