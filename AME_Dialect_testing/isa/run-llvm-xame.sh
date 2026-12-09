#!/usr/bin/env bash
set -euo pipefail

usage() {
    echo "Usage: AME_GEM5=/path/to/AME_gem5 bash run-llvm.sh case path/to/case.json" >&2
    exit 2
}

[[ $# -eq 2 && "$1" == "case" && -f "$2" ]] || usage

lab=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

: "${AME_GEM5:?Set AME_GEM5 to the AME_gem5 checkout}"

gem5_root=$(cd "$AME_GEM5" && pwd)
runtime="$gem5_root/example/common"

gem5="${GEM5_BIN:-$gem5_root/build/RISCV/gem5.opt}"

llvm_root="${LLVM_ROOT:-$gem5_root/toolchain/install}"
clang="${CLANG:-$llvm_root/bin/clang}"
llvm_objdump="${LLVM_OBJDUMP:-$llvm_root/bin/llvm-objdump}"

prefix="${RISCV_PREFIX:-$HOME/toolchains/riscv-gcc/bin/riscv-none-elf-}"
readelf="${RISCV_READELF:-${prefix}readelf}"

for tool in "$clang" "$llvm_objdump" "$readelf" "$gem5"; do
    [[ -x "$tool" ]] || {
        echo "[FAIL] Tool not found: $tool"
        exit 2
    }
done

[[ -f "$runtime/crt0.S" &&
   -f "$runtime/runtime.c" &&
   -f "$runtime/link.ld" ]] || {
    echo "[FAIL] Missing AME_gem5 runtime"
    exit 2
}

results="${ZTT_RESULTS:-$lab/results}"
mkdir -p "$results"
results=$(cd "$results" && pwd)

out=$(mktemp -d "$results/llvm.XXXXXX")
elf="$out/probe.elf"

echo "Artifacts: $out"

git -C "$gem5_root" rev-parse HEAD \
    > "$out/gem5-source.txt" 2>/dev/null || true

# Generate the test case.
cp "$2" "$out/case.json"

PYTHONDONTWRITEBYTECODE=1 \
python3 "$lab/case_recipe.py" "$out/case.json" "$out"

# LLVM compilation flags.
flags=(
    --target=riscv64-unknown-elf
    -march=rv64gc_xame
    -Xclang -target-feature -Xclang +xame-gem5
    -mabi=lp64d
    -O2 -g
    -Wall -Wextra -Werror
    -ffreestanding
    -fno-builtin
    -mcmodel=medany
    -fno-unwind-tables
    -fno-asynchronous-unwind-tables
    -ffunction-sections
    -fdata-sections
    -fno-vectorize
    -fno-slp-vectorize
    -DCASE_CUSTOM
    -I"$runtime/include"
    -I"$lab"
)

sources=(
    "$runtime/crt0.S"
    "$runtime/runtime.c"
    "$lab/main.c"
    "$lab/trap.S"
    "$out/case.S"
    "$out/case.c"
)

# LLVM LLD linking.
link=(
    -fuse-ld=lld
    -nostdlib
    -static
    -Wl,-T,"$runtime/link.ld"
    -Wl,--gc-sections
    -Wl,--build-id=none
)

{
    printf '%q ' "$clang" "${flags[@]}" "${sources[@]}" "${link[@]}" -o "$elf"
    printf '\n'

    "$clang" --version

    "$clang" "${flags[@]}" "${sources[@]}" "${link[@]}" -o "$elf"
} 2>&1 | tee "$out/build.log"

# Disassembly and ELF inspection.
"$llvm_objdump" -d \
    --mattr=+xame,+xame-gem5 \
    "$elf" > "$out/probe.dis"

"$readelf" -h -l -A -s "$elf" > "$out/probe.readelf"

echo "[PASS] LLVM compilation and linking"

if [[ "${ZTT_BUILD_ONLY:-0}" == 1 ]]; then
    echo "[PASS] LLVM build-only"
    exit 0
fi

# Run on AME_gem5.
[[ -f "$gem5_root/example/ame_config.py" ]] || {
    echo "[FAIL] AME configuration not found"
    exit 2
}

debug=()
if [[ "${ZTT_TRACE:-1}" == 1 ]]; then
    debug=(--debug-flags=Exec --debug-file=exec.log)
fi

cmdline=$(python3 -c \
    'import shlex,sys; print(shlex.quote(sys.argv[1]))' "$elf")

run_status=0

{
    printf '%q ' "$gem5" -d "$out/m5out" "${debug[@]}" \
        "$gem5_root/example/ame_config.py" \
        --cpu minor --mem-size 128MiB --cmd "$cmdline"
    printf '\n'

    timeout "${ZTT_TIMEOUT:-60s}" \
        "$gem5" -d "$out/m5out" "${debug[@]}" \
        "$gem5_root/example/ame_config.py" \
        --cpu minor --mem-size 128MiB --cmd "$cmdline"
} 2>&1 | tee "$out/run.log" || run_status=$?

sed -n 's/^ACTUAL //p' "$out/run.log" > "$out/actual.txt"

if (( run_status != 0 )); then
    echo "[FAIL] LLVM + AME_gem5 execution"
    exit "$run_status"
fi

grep -Fxq "PASS case" "$out/run.log" || {
    echo "[FAIL] No guest PASS marker. See $out/run.log"
    exit 2
}

echo "[PASS] LLVM + AME_gem5 case"
echo "Report directory: $out"
