#!/usr/bin/env bash
# Runtime follow-up for negative (level-1) AME Dialect probes that survived the
# compile chain (ACCEPT in run_negative_dialect_r7.sh).
#
# Each listed probe is carried through the exact positive R7 pipeline:
# prepare (ownership helpers + C checker) -> buddy-opt/translate -> buddy-llc
# -> AME Clang assembler -> ld.lld -> AME-gem5.
#
# The target instruction always comes from the (invalid) hand-written probe.
# The JSON file contributes only input data and the expected words of the
# *valid* instruction, so "PASS case" means the invalid program silently
# behaved exactly like the valid one.
#
# Outcome kinds:
#   GUEST_PASS  gem5 exit 0 and the guest printed "PASS case"
#   GUEST_FAIL  gem5 exit 0 but no "PASS case" (result/status/ownership
#               mismatch); details in run.log
#   TRAP        the guest reported a trap via ztt_report_trap
#   GEM5_FAIL   gem5 itself failed (non-zero exit, no guest verdict)
set -uo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
POSITIVE_RUNNER="$PROJECT_ROOT/run_manual_dialect_gem5_r7.sh"

# id:mnemonic[:json] (all six probes target ame.mcolgather.ew). When no json is
# given the positive runner's resolve_case picks isa/examples/<mnemonic>.json.
PROBE_JSON_DIR="$PROJECT_ROOT/Negative_AME_Dialect_Probes/json"
RUNTIME_PROBES=(
    N04_elem_i64:mcolgather.ew
    N08_load_untyped:mcolgather.ew
    N10_msettyp_i32:mcolgather.ew
    N11_mixed_elem_type:mcolgather.ew
    N20_descriptor_zero:mcolgather.ew
    "N21_same_value_two_slots:mcolgather.ew:$PROBE_JSON_DIR/mcolgather.ew.md_eq_ms2.json"
)

[[ -f "$POSITIVE_RUNNER" ]] || { echo "[FAIL] Positive runner not found: $POSITIVE_RUNNER" >&2; exit 2; }

# Reuse the helper functions of the positive runner without running its loop.
eval "$(
    sed -n '/^resolve_case() {/,/^}/p' "$POSITIVE_RUNNER"
    sed -n '/^prepare_case() {/,/^}/p' "$POSITIVE_RUNNER"
)" || { echo "[FAIL] Cannot extract prepare_case/resolve_case from $POSITIVE_RUNNER" >&2; exit 2; }

BUDDY_BIN="${BUDDY_BIN:-$HOME/AME_Dialect_env/buddy-v0.1.8/bin}"
export BUDDY_BIN
AME_GEM5="${AME_GEM5:-$HOME/AME_gem5-ztt}"
LLVM_ROOT="${LLVM_ROOT:-$AME_GEM5/toolchain/install}"
CLANG="${CLANG:-$LLVM_ROOT/bin/clang}"
LLVM_OBJDUMP="${LLVM_OBJDUMP:-$LLVM_ROOT/bin/llvm-objdump}"
GEM5="${GEM5_BIN:-$AME_GEM5/build/RISCV/gem5.opt}"
RUNTIME="$AME_GEM5/example/common"
ISA_DIR="${ISA_DIR:-$PROJECT_ROOT/isa}"
CASE_ROOT="${R7_CASE_DIR:-$ISA_DIR}"
PILOT_RUN="${PILOT_RUN:-$PROJECT_ROOT/pilot/run.sh}"
RESULTS_ROOT="${R7_GEM5_RESULTS:-$PROJECT_ROOT/results}"
PROBE_ROOT="${NEG_MLIR_ROOT:-$PROJECT_ROOT/Negative_AME_Dialect_Probes/mlir}"
BUDDY_MATTR="${BUDDY_MATTR:-+m,+xame,+xame-gem5}"
LLC_TIMEOUT="${BUDDY_LLC_TIMEOUT:-60s}"
GEM5_TIMEOUT="${ZTT_TIMEOUT:-60s}"

fail_setup() { echo "[FAIL] $*" >&2; exit 2; }

for tool in buddy-opt buddy-translate buddy-llc; do
    [[ -x "$BUDDY_BIN/$tool" ]] || fail_setup "Cannot execute $BUDDY_BIN/$tool"
done
for f in "$PILOT_RUN" "$CLANG" "$LLVM_OBJDUMP" "$GEM5" "$RUNTIME/crt0.S" "$RUNTIME/runtime.c" \
    "$RUNTIME/link.ld" "$AME_GEM5/example/ame_config.py" "$ISA_DIR/main.c" "$ISA_DIR/trap.S"; do
    [[ -e "$f" ]] || fail_setup "Missing required file/tool: $f"
done
for cmd in python3 timeout grep tee tail; do
    command -v "$cmd" >/dev/null 2>&1 || fail_setup "$cmd not found"
done

mkdir -p "$RESULTS_ROOT" || fail_setup "Cannot create results directory: $RESULTS_ROOT"
STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/negative-dialect-gem5-r7.$STAMP"
mkdir -p "$BATCH_DIR" || fail_setup "Cannot create $BATCH_DIR"
SUMMARY="$BATCH_DIR/summary.tsv"
printf 'ID\tMNEMONIC\tOUTCOME\tGEM5_RC\tEXIT_CAUSE\tTRAP\tAMESTATUS\tGUEST_LINES\tPROBE\n' > "$SUMMARY"

echo "Buddy bin: $BUDDY_BIN"
echo "Results:  $BATCH_DIR"

record() { printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$@" >> "$SUMMARY"; }

extract_exit_cause() { grep -oE 'gem5 exit: [A-Za-z_:0-9]+' "$1" | tail -1 | sed 's/^gem5 exit: //'; }
extract_trap() { grep -m1 -E '^trap mcause=' "$1" | sed 's/^trap //'; }
extract_status() {
    local line
    line=$(grep -m1 -E '^(PASS|FAIL) amestatus' "$1")
    if [[ -z "$line" ]]; then echo "-"; else echo "$line" | sed -E 's/^(PASS|FAIL) amestatus[:=].*/\1/'; fi
}
guest_verdict_lines() { grep -E '^(PASS|FAIL|trap) ' "$1" | sed 's/^/           /'; }

index=0
for entry in "${RUNTIME_PROBES[@]}"; do
    id="${entry%%:*}"
    rest="${entry#*:}"
    mnemonic="${rest%%:*}"
    json_override=""
    [[ "$rest" == *:* ]] && json_override="${rest#*:}"
    index=$((index + 1))
    out="$BATCH_DIR/$(printf '%02d' "$index").$id"
    mkdir -p "$out"
    # pilot/run.sh lower creates this directory itself.
    lower_dir="$out/lower"
    asm="$out/manual-dialect.s"
    asm_for_clang="$out/manual-dialect.clang.s"
    obj="$out/manual-dialect.o"
    elf="$out/probe.elf"

    gem5_rc="-" cause="-" trap="-" status="-" guest="-"
    echo "------------------------------------------------------------"
    echo "[$id] $mnemonic"

    probe=( "$PROBE_ROOT/$id"*.mlir )
    if (( ${#probe[@]} != 1 )); then
        echo "[FAIL] expected exactly one probe file for $id"
        record "$id" "$mnemonic" MISSING_PROBE "$gem5_rc" "$cause" "$trap" "$status" "$guest" "-"
        continue
    fi
    probe="${probe[0]}"

    if [[ -n "$json_override" ]]; then
        json="$json_override"
        [[ -f "$json" ]] || { echo "[FAIL] JSON override not found: $json"; record "$id" "$mnemonic" JSON_CASE_ERROR "$gem5_rc" "$cause" "$trap" "$status" "$guest" "$probe"; continue; }
    elif ! json="$(resolve_case "$mnemonic")"; then
        echo "[FAIL] cannot resolve JSON case"
        record "$id" "$mnemonic" JSON_CASE_ERROR "$gem5_rc" "$cause" "$trap" "$status" "$guest" "$probe"
        continue
    fi
    if ! prepare_case "$probe" "$json" "$mnemonic" "$out" >"$out/prepare.log" 2>&1; then
        tail -20 "$out/prepare.log"
        record "$id" "$mnemonic" PREPARE_FAIL "$gem5_rc" "$cause" "$trap" "$status" "$guest" "$probe"
        continue
    fi
    cat "$out/mapping.txt" | sed 's/^/       /'

    if ! bash "$PILOT_RUN" verify "$out/input.with-ownership.mlir" >"$out/verify.log" 2>&1; then
        tail -20 "$out/verify.log"
        record "$id" "$mnemonic" VERIFY_FAIL "$gem5_rc" "$cause" "$trap" "$status" "$guest" "$probe"
        continue
    fi
    if ! bash "$PILOT_RUN" lower "$out/input.with-ownership.mlir" "$lower_dir" >"$out/lower-wrapper.log" 2>&1; then
        tail -20 "$out/lower-wrapper.log"
        record "$id" "$mnemonic" LOWER_FAIL "$gem5_rc" "$cause" "$trap" "$status" "$guest" "$probe"
        continue
    fi
    if ! grep -Fq "@llvm.riscv.ztt.${mnemonic}" "$lower_dir/buddy.ll"; then
        echo "[FAIL] target intrinsic missing from buddy.ll"
        record "$id" "$mnemonic" INTRINSIC_MISSING "$gem5_rc" "$cause" "$trap" "$status" "$guest" "$probe"
        continue
    fi

    (
        ulimit -c 0
        timeout "$LLC_TIMEOUT" "$BUDDY_BIN/buddy-llc" "$lower_dir/buddy.ll" \
            -filetype=asm -mtriple=riscv64 -target-abi=lp64d \
            -mattr="$BUDDY_MATTR" -o "$asm" >"$out/llc.log" 2>&1
    )
    if (( $? != 0 )) || [[ ! -s "$asm" ]]; then
        tail -40 "$out/llc.log"
        record "$id" "$mnemonic" LLC_FAIL "$gem5_rc" "$cause" "$trap" "$status" "$guest" "$probe"
        continue
    fi
    if ! grep -qF -- "$mnemonic" "$asm"; then
        echo "[FAIL] target mnemonic missing from Buddy assembly"
        record "$id" "$mnemonic" TARGET_ASM_MISSING "$gem5_rc" "$cause" "$trap" "$status" "$guest" "$probe"
        continue
    fi
    grep -nE '^\s*(msettyp|mls\.rm|mss\.rm|mcol[a-z]+\.|ame\.)' "$asm" | sed 's/^/       /'

    # Same workaround as the positive runner: drop Buddy's xame arch attribute
    # from a temporary copy before handing the assembly to the AME assembler.
    if grep -Eq '^[[:space:]]*\.attribute[[:space:]]+5[[:space:]]*,' "$asm"; then
        sed -E '/^[[:space:]]*\.attribute[[:space:]]+5[[:space:]]*,/d' "$asm" > "$asm_for_clang"
    else
        cp "$asm" "$asm_for_clang"
    fi

    if ! "$CLANG" --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d \
        -c "$asm_for_clang" -o "$obj" >"$out/assemble.log" 2>&1; then
        tail -20 "$out/assemble.log"
        record "$id" "$mnemonic" ASSEMBLE_FAIL "$gem5_rc" "$cause" "$trap" "$status" "$guest" "$probe"
        continue
    fi

    if ! "$CLANG" --target=riscv64-unknown-elf -march=rv64gcv_boscztt -mboscztt-profile=ame-gem5 -mabi=lp64d \
        -O2 -g -Wall -Wextra -Werror -ffreestanding -fno-builtin -mcmodel=medany \
        -fno-unwind-tables -fno-asynchronous-unwind-tables -ffunction-sections -fdata-sections \
        -fno-vectorize -fno-slp-vectorize -DCASE_CUSTOM \
        -I"$RUNTIME/include" -I"$ISA_DIR" -I"$out" \
        "$RUNTIME/crt0.S" "$RUNTIME/runtime.c" "$ISA_DIR/main.c" "$ISA_DIR/trap.S" \
        "$out/check.c" "$obj" \
        -fuse-ld=lld -nostdlib -static -Wl,-T,"$RUNTIME/link.ld" -Wl,--gc-sections -Wl,--build-id=none \
        -o "$elf" >"$out/link.log" 2>&1; then
        tail -40 "$out/link.log"
        record "$id" "$mnemonic" LINK_FAIL "$gem5_rc" "$cause" "$trap" "$status" "$guest" "$probe"
        continue
    fi

    "$LLVM_OBJDUMP" -d --mattr=+boscztt,+boscztt-ame-gem5 "$elf" >"$out/probe.dis" 2>"$out/objdump.log"
    echo "       ELF target instruction(s):"
    grep -E -- "$mnemonic|ame\.(acquire|release)" "$out/probe.dis" | sed 's/^/         /'

    cmdline="$(python3 -c 'import shlex,sys; print(shlex.quote(sys.argv[1]))' "$elf")"
    timeout "$GEM5_TIMEOUT" "$GEM5" \
        -d "$out/m5out" --debug-flags=Exec --debug-file=exec.log \
        "$AME_GEM5/example/ame_config.py" \
        --cpu minor --mem-size 128MiB --cmd "$cmdline" >"$out/run.log" 2>&1
    gem5_rc=$?
    cause="$(extract_exit_cause "$out/run.log")"
    trap="$(extract_trap "$out/run.log")"
    status="$(extract_status "$out/run.log")"
    guest="$(grep -E '^(PASS case|FAIL |trap )' "$out/run.log" | head -3 | tr '\n' ';' | sed 's/;$//')"

    # ame_config.py propagates the guest's exit code, so a non-zero gem5 rc
    # with an ApplicationExit cause is a guest-side verdict, not a gem5 fault.
    # ztt_report_trap exits with code 3 through the same semihosting path.
    if [[ "$cause" == "semi:ADP_Stopped_ApplicationExit" ]] && grep -Fxq 'PASS case' "$out/run.log"; then
        outcome=GUEST_PASS
    elif [[ -n "$trap" ]]; then
        outcome=TRAP
    elif [[ "$cause" == "semi:ADP_Stopped_ApplicationExit" || $gem5_rc == 0 ]]; then
        outcome=GUEST_FAIL
    else
        outcome=GEM5_FAIL
    fi
    echo "       -> $outcome (gem5 rc=$gem5_rc, $cause)"
    guest_verdict_lines "$out/run.log"
    record "$id" "$mnemonic" "$outcome" "$gem5_rc" "${cause:--}" "${trap:--}" "$status" "$guest" "$probe"
done

echo "============================================================"
echo " NEGATIVE AME DIALECT -> AME-gem5 SUMMARY"
echo "============================================================"
awk -F'\t' 'NR>1 { n++; o[$3]++ } END {
    printf "Total=%d GUEST_PASS=%d GUEST_FAIL=%d TRAP=%d GEM5_FAIL=%d STAGE_FAIL=%d\n", n, o["GUEST_PASS"], o["GUEST_FAIL"], o["TRAP"], o["GEM5_FAIL"], n-o["GUEST_PASS"]-o["GUEST_FAIL"]-o["TRAP"]-o["GEM5_FAIL"] }' "$SUMMARY"
echo "Summary: $SUMMARY"
echo "Results: $BATCH_DIR"
echo "============================================================"
exit 0
