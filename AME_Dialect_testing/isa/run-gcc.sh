#!/usr/bin/env bash
set -euo pipefail

usage() {
    echo "Usage: ./run-gcc.sh case path/to/case.json" >&2
    exit 2
}

[[ $# -eq 2 && "$1" == "case" && -f "$2" ]] || usage

lab=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)

AME_GEM5="${AME_GEM5:-$HOME/AME_gem5-ztt}"
gem5_root=$(cd "$AME_GEM5" && pwd)
runtime="$gem5_root/example/common"

prefix="${RISCV_PREFIX:-$HOME/toolchains/riscv-gcc/bin/riscv-none-elf-}"

gcc="${RISCV_GCC:-${prefix}gcc}"
objdump="${RISCV_OBJDUMP:-${prefix}objdump}"
readelf="${RISCV_READELF:-${prefix}readelf}"
gem5="${GEM5_BIN:-$gem5_root/build/RISCV/gem5.opt}"

for tool in "$gcc" "$objdump" "$readelf" "$gem5"; do
    [[ -x "$tool" ]] || {
        echo "[FAIL] Tool not found: $tool"
        exit 2
    }
done

[[ -f "$runtime/crt0.S" &&
   -f "$runtime/runtime.c" &&
   -f "$runtime/link.ld" &&
   -f "$runtime/include/stdio.h" ]] || {
    echo "[FAIL] Missing AME_gem5 runtime files"
    exit 2
}

results="${ZTT_RESULTS:-$lab/results}"
mkdir -p "$results"
results=$(cd "$results" && pwd)

out=$(mktemp -d "$results/gcc.XXXXXX")
elf="$out/probe.elf"

echo "Artifacts: $out"

cp "$2" "$out/case.json"

# Generate handwritten AME assembly and test checker.
PYTHONDONTWRITEBYTECODE=1 \
python3 "$lab/case_recipe.py" "$out/case.json" "$out"

# GCC compilation flags.
flags=(
    -march=rv64gcv
    -mabi=lp64d
    -O2 -g
    -Wall -Wextra
    -ffreestanding
    -fno-builtin
    -mcmodel=medany
    -fno-unwind-tables
    -fno-asynchronous-unwind-tables
    -ffunction-sections
    -fdata-sections
    -fno-tree-vectorize
    -fno-tree-slp-vectorize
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

link=(
    -nostdlib
    -static
    -Wl,-T,"$runtime/link.ld"
    -Wl,--gc-sections
    -Wl,--build-id=none
    -Wl,-Map,"$out/probe.map"
)

# GCC compilation and linking.
set +e
{
    printf '%q ' "$gcc" "${flags[@]}" "${sources[@]}" "${link[@]}" -o "$elf"
    printf '\n'
    "$gcc" "${flags[@]}" "${sources[@]}" "${link[@]}" -o "$elf"
} 2>&1 | tee "$out/build.log"
build_status=${PIPESTATUS[0]}
set -e

if (( build_status != 0 )); then
    echo "[FAIL] GCC compilation and linking"
    echo "Report directory: $out"
    exit "$build_status"
fi

"$objdump" -d "$elf" > "$out/probe.dis"
"$readelf" -h -l -A -s "$elf" > "$out/probe.readelf"

echo "[PASS] GCC compilation and linking"

if [[ "${ZTT_BUILD_ONLY:-0}" == 1 ]]; then
    echo "[PASS] GCC build-only"
    echo "Report directory: $out"
    exit 0
fi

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

set +e
timeout "${ZTT_TIMEOUT:-60s}" \
    "$gem5" -d "$out/m5out" "${debug[@]}" \
    "$gem5_root/example/ame_config.py" \
    --cpu minor --mem-size 128MiB --cmd "$cmdline" \
    2>&1 | tee "$out/run.log"
run_status=${PIPESTATUS[0]}
set -e

sed -n 's/^ACTUAL //p' "$out/run.log" > "$out/actual.txt"

if (( run_status != 0 )); then
    echo "[FAIL] GCC + AME_gem5 execution"
    echo "Report directory: $out"
    exit "$run_status"
fi

grep -Fxq "PASS case" "$out/run.log" || {
    echo "[FAIL] No guest PASS marker"
    echo "Report directory: $out"
    exit 2
}

echo "[PASS] GCC + AME_gem5 case"
echo "Report directory: $out"
