#!/usr/bin/env bash
# AME Dialect route for one Ztt JSON case (Buddy-MLIR >= v0.1.5, ZTT v0.6 dialect):
#   JSON -> gen_case.py -> case.mlir -> buddy-opt --lower-ame -> buddy-translate
#        -> LLVM IR -> buddy-llc (+xame,+xame-gem5) -> ame_case.o
#        -> Ruyi clang harness + AME_gem5 runtime -> program.elf -> gem5 -> PASS
set -euo pipefail

lab=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
root=$(cd "$lab/.." && pwd)
profile=clang-runtime-u32-m32-a4

usage() {
    cat >&2 <<'HELP'
bash ame/run.sh case path/to/case.json
bash ame/run.sh lower RESULT_DIRECTORY          (re-run lowering in an existing result dir)
bash ame/run.sh build RESULT_DIRECTORY          (re-run compile/link)
bash ame/run.sh simulate RESULT_DIRECTORY       (re-run gem5)
Environment: BUDDY_BIN, RUYI_CLANG, AME_GEM5 [, GEM5_BIN] [, ZTT_TIMEOUT] [, ZTT_TRACE]
HELP
    exit 2
}

defaults() {
    : "${AME_GEM5:?Set AME_GEM5 to the fixed AME_gem5 checkout}"
    export AME_GEM5
    BUDDY_BIN=${BUDDY_BIN:-/home/dw/AME_Dialect_env/buddy-v0.1.8/bin}
    RUYI_CLANG=${RUYI_CLANG:-/home/dw/AME_Dialect_env/ruyi-build/bin/clang}
    export BUDDY_BIN RUYI_CLANG
    for tool in "$BUDDY_BIN/buddy-opt" "$BUDDY_BIN/buddy-translate" "$BUDDY_BIN/buddy-llc" "$RUYI_CLANG"; do
        [[ -x "$tool" ]] || { echo "Tool not found: $tool" >&2; exit 2; }
    done
    # Probe the dialect instead of parsing --help: a legacy Buddy only knows ame.mma.
    if ! printf 'module {}\n' | "$BUDDY_BIN/buddy-opt" --lower-ame -o /dev/null >/dev/null 2>&1; then
        echo "This buddy-opt has no --lower-ame pass; use Buddy-MLIR >= v0.1.8" >&2
        exit 2
    fi
    runtime="$AME_GEM5/example/common"
    [[ -f "$runtime/crt0.S" && -f "$runtime/runtime.c" && -f "$runtime/link.ld" ]] || {
        echo "Missing the AME_gem5 standalone runtime under $runtime" >&2; exit 2; }
}

lower() {
    local out=$1
    "$BUDDY_BIN/buddy-opt" "$out/case.mlir" \
        --lower-ame --convert-scf-to-cf --convert-cf-to-llvm \
        --convert-arith-to-llvm --convert-func-to-llvm \
        --reconcile-unrealized-casts -o "$out/lowered.mlir" 2>&1 | tee "$out/lower.log"
    "$BUDDY_BIN/buddy-translate" --buddy-to-llvmir "$out/lowered.mlir" \
        -o "$out/buddy.ll" 2>&1 | tee "$out/translate.log"
    grep -oE '@llvm\.riscv\.ztt\.[a-z0-9.]+' "$out/buddy.ll" | sort -u > "$out/intrinsics.txt"
    cat "$out/intrinsics.txt"
}

build() {
    local out=$1 llvm_bin status=0
    llvm_bin=$(cd "$(dirname "$RUYI_CLANG")" && pwd)
    local runtime="$AME_GEM5/example/common"
    local features=+m,+f,+d,+xame,+xame-gem5
    local cflags=(--target=riscv64-unknown-elf -march=rv64gc_ztt -mabi=lp64d
                  -mztt-profile="$profile" -mcmodel=medany -O2 -ffreestanding -fno-builtin
                  -ffunction-sections -fdata-sections -fno-vectorize -fno-slp-vectorize
                  -Wall -Wextra -Werror -nostdlib -c)
    {
        "$BUDDY_BIN/buddy-opt" --version | head -2
        "$RUYI_CLANG" --version | head -1
        "$BUDDY_BIN/buddy-llc" "$out/buddy.ll" -mtriple=riscv64 -mattr="$features" \
            -target-abi=lp64d -verify-machineinstrs -filetype=asm -o "$out/ame_case.s"
        "$BUDDY_BIN/buddy-llc" "$out/buddy.ll" -mtriple=riscv64 -mattr="$features" \
            -target-abi=lp64d -verify-machineinstrs -filetype=obj -o "$out/ame_case.o"
        "$RUYI_CLANG" "${cflags[@]}" -I"$runtime/include" "$runtime/crt0.S" -o "$out/crt0.o"
        "$RUYI_CLANG" "${cflags[@]}" -I"$runtime/include" "$runtime/runtime.c" -o "$out/runtime.o"
        "$RUYI_CLANG" "${cflags[@]}" -I"$runtime/include" -I"$out" -I"$lab" -I"$root/isa" \
            "$lab/main.c" -o "$out/main.o"
        "$llvm_bin/ld.lld" -m elf64lriscv --static -nostdlib -T "$runtime/link.ld" \
            --gc-sections --build-id=none -o "$out/program.elf" \
            "$out/crt0.o" "$out/runtime.o" "$out/main.o" "$out/ame_case.o"
        "$llvm_bin/llvm-objdump" -d --mattr=+ztt "$out/program.elf" > "$out/program.dis"
    } 2>&1 | tee "$out/build.log"
    # The target mnemonic must appear exactly once inside ame_case, and nowhere else.
    local target target_fn=ame_case
    target=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["instruction"])' "$out/case.json")
    awk -v fn="$target_fn" '
        $0 ~ "<" fn ">:" { inside = 1; next }
        inside && /^[0-9a-f]+ <.*>:$/ { inside = 0 }
        inside && /^[0-9a-f]+:/ { print }' "$out/program.dis" > "$out/ame_case.dis"
    grep -E "[[:space:]]${target//./\\.}([[:space:]]|\$)" "$out/ame_case.dis" > "$out/target-lines.txt" || true
    if [[ $(wc -l < "$out/target-lines.txt") -ne 1 ]]; then
        echo "Expected exactly one '$target' inside ame_case, found $(wc -l < "$out/target-lines.txt")" >&2
        return 2
    fi
    # objdump line: "80000960: 6620802b \tmcolgather.ew m0, m1, m2"
    awk '{ sub(/:$/, "", $1); print "0x" $1 }' "$out/target-lines.txt" > "$out/target-pc.txt"
    cat "$out/target-pc.txt"
}

simulate() {
    local out=$1 gem5_status=0
    local gem5="${GEM5_BIN:-$AME_GEM5/build/RISCV/gem5.opt}"
    local pc target
    pc=$(cat "$out/target-pc.txt")
    target=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["instruction"])' "$out/case.json")
    [[ -x "$gem5" && -f "$AME_GEM5/example/ame_config.py" ]] || {
        echo "Build AME_gem5 or set GEM5_BIN to its executable." >&2; return 2; }
    local debug=()
    if [[ "${ZTT_TRACE:-1}" == 1 ]]; then
        debug=(--debug-flags=Exec --debug-file=exec.log)
    fi
    local command
    command=$(python3 -c 'import shlex, sys; print(shlex.quote(sys.argv[1]))' "$out/program.elf")
    {
        printf '%q ' "$gem5" -d "$out/m5out" "${debug[@]}" \
            "$AME_GEM5/example/ame_config.py" --cpu minor --mem-size 128MiB --cmd "$command"
        printf '\n'
        timeout "${ZTT_TIMEOUT:-60s}" "$gem5" -d "$out/m5out" "${debug[@]}" \
            "$AME_GEM5/example/ame_config.py" --cpu minor --mem-size 128MiB --cmd "$command"
    } 2>&1 | tee "$out/run.log" || gem5_status=$?
    sed -n 's/^ACTUAL //p' "$out/run.log" > "$out/actual.txt"
    {
        printf 'Target address: %s\n' "$pc"
        if [[ -f "$out/m5out/exec.log" ]]; then
            grep -E "[[:space:]]${pc}[[:space:]]" "$out/m5out/exec.log" | grep -F "ztt_$(echo "$target" | tr '.' '_')" || true
        fi
    } > "$out/target.log"
    cat "$out/target.log"
    local status=$gem5_status
    if (( gem5_status == 0 )) && ! grep -Fxq 'PASS case' "$out/run.log"; then
        echo "Missing the guest PASS marker" | tee -a "$out/run.log"
        status=2
    fi
    if (( gem5_status == 0 )) && ! grep -q 'ztt_' "$out/target.log"; then
        echo "Missing the target instruction record in the execution trace" | tee -a "$out/run.log"
        status=2
    fi
    printf 'gem5_exit=%s\ncase_exit=%s\n' "$gem5_status" "$status" | tee -a "$out/run.log"
    return "$status"
}

case ${1:-} in
    case)
        [[ $# == 2 && -f "$2" ]] || usage
        defaults
        results="${ZTT_RESULTS:-$lab/results}"
        mkdir -p "$results"
        out=$(mktemp -d "$(cd "$results" && pwd)/ame.XXXXXX")
        echo "Artifacts: $out"
        cp "$2" "$out/case.json"
        git -C "$AME_GEM5" rev-parse HEAD > "$out/gem5-source.txt" 2>/dev/null || true
        PYTHONDONTWRITEBYTECODE=1 python3 "$lab/gen_case.py" "$out/case.json" "$out"
        lower "$out"
        build "$out"
        simulate "$out"
        ;;
    lower|build|simulate)
        [[ $# == 2 && -d "$2" ]] || usage
        defaults
        "$1" "$2"
        ;;
    *) usage ;;
esac
