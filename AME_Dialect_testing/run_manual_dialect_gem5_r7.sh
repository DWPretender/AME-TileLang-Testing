#!/usr/bin/env bash
# End-to-end execution of the 20 hand-written R7 AME Dialect probes on AME-gem5.
# The R7 instruction itself always comes from the hand-written MLIR source.
# Existing JSON files are used ONLY as test data / expected-result descriptions.

set -uo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PILOT_RUN="${PILOT_RUN:-$PROJECT_ROOT/pilot/run.sh}"
DEFAULT_MANUAL_MLIR_ROOT="$PROJECT_ROOT/R7_Manual_AME_Dialect_Probes/mlir"
if [[ ! -d "$DEFAULT_MANUAL_MLIR_ROOT" ]]; then
    DEFAULT_MANUAL_MLIR_ROOT="$PROJECT_ROOT"
fi
MANUAL_MLIR_ROOT="${MANUAL_MLIR_ROOT:-$DEFAULT_MANUAL_MLIR_ROOT}"
CASE_ROOT="${R7_CASE_DIR:-$PROJECT_ROOT/isa}"
ISA_DIR="${ISA_DIR:-$PROJECT_ROOT/isa}"
RESULTS_ROOT="${R7_GEM5_RESULTS:-$PROJECT_ROOT/results}"

BUDDY_BIN="${BUDDY_BIN:-$HOME/AME_Dialect_env/buddy-v0.1.8/bin}"
export BUDDY_BIN
BUDDY_MATTR="${BUDDY_MATTR:-+m,+xame,+xame-gem5}"
LLC_TIMEOUT="${BUDDY_LLC_TIMEOUT:-60s}"

AME_GEM5="${AME_GEM5:-$HOME/AME_gem5-ztt}"
LLVM_ROOT="${LLVM_ROOT:-$AME_GEM5/toolchain/install}"
CLANG="${CLANG:-$LLVM_ROOT/bin/clang}"
LLVM_OBJDUMP="${LLVM_OBJDUMP:-$LLVM_ROOT/bin/llvm-objdump}"
GEM5="${GEM5_BIN:-$AME_GEM5/build/RISCV/gem5.opt}"
RUNTIME="$AME_GEM5/example/common"
ZTT_TIMEOUT="${ZTT_TIMEOUT:-60s}"
ZTT_TRACE="${ZTT_TRACE:-1}"

R7_INSNS=(
    mcolgather.ew
    mcolid.ew
    mcolshift.ew.x
    mcolunzip.ew
    mcolzip.ew
    mreduceadd.col
    mreduceadd.row
    mreducemax.col
    mreducemax.row
    mreducemin.col
    mreducemin.row
    mrowgather.ew
    mrowid.ew
    mrowshift.ew.x
    mrowunzip.ew
    mrowzip.ew
    mrowscatadd.ew
    mcolscatadd.ew
    mrowscatmax.ew
    mcolscatmax.ew
)

fail_setup() {
    echo "[FAIL] $*" >&2
    exit 2
}

[[ -d "$MANUAL_MLIR_ROOT" ]] || fail_setup "Manual MLIR directory not found: $MANUAL_MLIR_ROOT"

for tool in buddy-opt buddy-translate buddy-llc; do
    [[ -x "$BUDDY_BIN/$tool" ]] || fail_setup "Cannot execute $BUDDY_BIN/$tool (check BUDDY_BIN)"
done

for f in \
    "$PILOT_RUN" \
    "$ISA_DIR/instructions.csv" \
    "$ISA_DIR/main.c" \
    "$ISA_DIR/trap.S" \
    "$CLANG" \
    "$LLVM_OBJDUMP" \
    "$GEM5" \
    "$RUNTIME/crt0.S" \
    "$RUNTIME/runtime.c" \
    "$RUNTIME/link.ld" \
    "$AME_GEM5/example/ame_config.py"
do
    [[ -e "$f" ]] || fail_setup "Missing required file/tool: $f"
done

for cmd in python3 timeout find grep tee awk tail head; do
    command -v "$cmd" >/dev/null 2>&1 || fail_setup "$cmd not found"
done

mkdir -p "$RESULTS_ROOT" || fail_setup "Cannot create results directory: $RESULTS_ROOT"
STAMP="$(date +%Y%m%d-%H%M%S)"
BATCH_DIR="$RESULTS_ROOT/manual-dialect-gem5-r7.$STAMP"
mkdir -p "$BATCH_DIR" || fail_setup "Cannot create $BATCH_DIR"
SUMMARY="$BATCH_DIR/summary.tsv"
printf 'NO\tINSTRUCTION\tSTATUS\tVERIFY\tLOWER\tINTRINSIC\tLLC\tASSEMBLE\tLINK\tGEM5\tMLIR_FILE\tJSON_FILE\tREPORT_DIR\n' > "$SUMMARY"

# Find the unique hand-written probe source, following test_r7_all_20.sh's rule.
resolve_mlir() {
    local mnemonic="$1"
    local function_name="${mnemonic//./_}"
    local file
    local matches=()

    while IFS= read -r -d '' file; do
        if grep -Fq "ame.${mnemonic}" "$file" &&
           grep -Eq "func\.func[[:space:]]+@probe_${function_name}([[:space:]]|\()" "$file"; then
            matches+=("$file")
        fi
    done < <(
        find "$MANUAL_MLIR_ROOT" \
            -type d \( -name .git -o -name build -o -name results -o -name __pycache__ \) -prune -o \
            -type f -name '*.mlir' -print0 2>/dev/null
    )

    if (( ${#matches[@]} == 0 )); then
        while IFS= read -r -d '' file; do
            if grep -Fq "ame.${mnemonic}" "$file" &&
               grep -Eq "func\.func[[:space:]]+@probe_${function_name}([[:space:]]|\()" "$file"; then
                matches+=("$file")
            fi
        done < <(find "$RESULTS_ROOT" -type f -name input.mlir -print0 2>/dev/null)
    fi

    if (( ${#matches[@]} == 1 )); then
        printf '%s\n' "${matches[0]}"
        return 0
    elif (( ${#matches[@]} > 1 )); then
        echo "[AMBIGUOUS] More than one MLIR source found for $mnemonic:" >&2
        printf '  %s\n' "${matches[@]}" >&2
        return 2
    fi
    return 1
}

# Prefer isa/examples/<mnemonic>.json. Otherwise accept exactly one matching
# case under examples/ or r7-variations/. JSON is never used to emit the target op.
resolve_case() {
    python3 - "$CASE_ROOT" "$1" <<'PY'
import json
import pathlib
import sys

root = pathlib.Path(sys.argv[1])
target = sys.argv[2]
preferred = root / "examples" / f"{target}.json"
if preferred.is_file():
    data = json.loads(preferred.read_text(encoding="utf-8"))
    if data.get("instruction") != target:
        raise SystemExit(f"case instruction mismatch in {preferred}")
    print(preferred.resolve())
    raise SystemExit(0)

matches = []
for subdir in (root / "examples", root / "r7-variations"):
    if not subdir.is_dir():
        continue
    for path in sorted(subdir.rglob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(data, dict) and data.get("instruction") == target:
            matches.append(path.resolve())

if len(matches) == 1:
    print(matches[0])
elif not matches:
    raise SystemExit(f"no JSON case found for {target} under {root}/examples or {root}/r7-variations")
else:
    raise SystemExit("multiple JSON cases found; add examples/" + target + ".json or narrow R7_CASE_DIR:\n" + "\n".join(map(str, matches)))
PY
}

# Generate a temporary ownership-augmented MLIR module and a C checker.
# The target op and its operands are parsed from the hand-written MLIR; JSON
# contributes only matrix inputs, scalar values and expected results.
prepare_case() {
    local mlir_file="$1" json_file="$2" mnemonic="$3" out_dir="$4"
    python3 - "$mlir_file" "$json_file" "$mnemonic" "$ISA_DIR/instructions.csv" "$out_dir" <<'PY'
import csv
import json
import pathlib
import re
import sys

mlir_path, json_path, mnemonic, inventory_path, out_dir = map(pathlib.Path, sys.argv[1:])
mnemonic = str(mnemonic)
out_dir = pathlib.Path(out_dir)
source = mlir_path.read_text(encoding="utf-8")
case = json.loads(json_path.read_text(encoding="utf-8"))


def die(message):
    raise SystemExit("[PREPARE FAIL] " + message)


def to_int(value):
    if isinstance(value, bool):
        die(f"boolean is not an integer: {value!r}")
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        try:
            return int(value, 0)
        except ValueError:
            die(f"invalid integer value: {value!r}")
    die(f"invalid integer value: {value!r}")


def reg_num(name):
    match = re.fullmatch(r"m(\d{1,2})", str(name))
    if not match:
        die(f"invalid matrix register name: {name!r}")
    number = int(match.group(1))
    if not 0 <= number <= 31:
        die(f"matrix register out of range: {name!r}")
    return number


def words16(value, label):
    if not isinstance(value, list) or len(value) != 16:
        die(f"{label} must contain exactly 16 32-bit words")
    result = []
    for item in value:
        number = to_int(item)
        if not -(1 << 31) <= number < (1 << 32):
            die(f"{label} value {item!r} does not fit a 32-bit word")
        result.append(number & 0xffffffff)
    return result

if case.get("instruction") != mnemonic:
    die(f"JSON instruction {case.get('instruction')!r} does not match {mnemonic}")
if case.get("expect_trap") is not None:
    die("expected-trap JSON cases are not supported by this normal-result runner")
if case.get("buffers") or case.get("after") or case.get("csrs"):
    die("this runner currently expects a direct probe case (JSON buffers, after helpers and extra CSRs are not supported)")
# A JSON before-helper may describe an additional setup/result not present in
# the hand-written single-op probe. It is ignored only when the target op
# operands themselves trace directly to mls/msettyp values below.

for name, dtype in case.get("types", {}).items():
    if dtype != "i32":
        die(f"only i32 matrix test data is supported; {name} has type {dtype!r}")

tiles = case.get("tiles", {})
expect = case.get("expect", {})
registers = case.get("registers", {})
fields = case.get("fields", {})
if not isinstance(tiles, dict) or not isinstance(expect, dict):
    die("JSON tiles and expect must be objects")
input_regs = sorted(tiles, key=reg_num)
for name in input_regs:
    words16(tiles[name], f"tiles.{name}")
output_regs = sorted((name for name in expect if name != "amestatus"), key=reg_num)
for name in output_regs:
    words16(expect[name], f"expect.{name}")
if not output_regs:
    die("JSON case has no expected matrix outputs")

with inventory_path.open(encoding="utf-8", newline="") as stream:
    inventory = {row["instruction"]: row for row in csv.DictReader(stream)}
if mnemonic not in inventory:
    die(f"{mnemonic} is absent from {inventory_path}")
syntax = inventory[mnemonic].get("syntax", "")
operand_names = re.findall(r"\b(md|ms1|ms2|rs1)\b", syntax.split(" ", 1)[-1])
if not operand_names:
    die(f"could not parse operand syntax for {mnemonic}: {syntax!r}")

function_name = "probe_" + mnemonic.replace(".", "_")
function_re = re.compile(
    rf"func\.func\s+@{re.escape(function_name)}\s*\((.*?)\)\s*(?:->\s*([^{{]+?))?\s*\{{",
    re.S,
)
function_match = function_re.search(source)
if not function_match:
    die(f"cannot find func.func @{function_name}(...) in {mlir_path}")
args_text = function_match.group(1)
return_type = (function_match.group(2) or "").strip()
if return_type not in ("", "()"):
    die(f"probe function must return void; found {return_type!r}")

# Extract this function body with brace counting so helper functions elsewhere
# in the file cannot affect the pointer-to-register analysis.
open_brace = function_match.end() - 1
depth = 0
close_brace = None
for index in range(open_brace, len(source)):
    if source[index] == "{":
        depth += 1
    elif source[index] == "}":
        depth -= 1
        if depth == 0:
            close_brace = index
            break
if close_brace is None:
    die(f"unterminated function body for @{function_name}")
body = source[open_brace + 1:close_brace]

if re.search(r"\bame\.(?:acquire|release)\b", body):
    die("the probe already contains ame.acquire/ame.release; refusing to double-acquire ownership")

target_ops = list(re.finditer(rf"\bame\.{re.escape(mnemonic)}\b", body))
if len(target_ops) != 1:
    die(f"expected exactly one ame.{mnemonic} in @{function_name}, found {len(target_ops)}")
# Parse the SSA operand list from the target operation.
target_tail = body[target_ops[0].end():]
operand_match = re.match(r"\s+(.*?)\s*:\s*\(", target_tail, re.S)
if not operand_match:
    die(f"cannot parse operands of ame.{mnemonic}")
op_values = [item.strip() for item in operand_match.group(1).split(",")]
if len(op_values) != len(operand_names):
    die(f"operand count mismatch: inventory has {operand_names}, MLIR has {op_values}")

# Parse function arguments. Current probes use !llvm.ptr and optionally i64.
args = []
for part in args_text.split(","):
    part = part.strip()
    if not part:
        continue
    match = re.match(r"(%[A-Za-z_.$][\w.$-]*)\s*:\s*(.+)$", part)
    if not match:
        die(f"cannot parse function argument: {part!r}")
    arg_name, arg_type = match.group(1), match.group(2).strip()
    if arg_type in ("!llvm.ptr", "ptr"):
        c_type = "uint32_t *"
        kind = "ptr"
    elif arg_type == "i64":
        c_type = "uint64_t"
        kind = "i64"
    else:
        die(f"unsupported probe argument type {arg_type!r} for {arg_name}")
    args.append({"name": arg_name, "type": arg_type, "c_type": c_type, "kind": kind})

arg_by_name = {arg["name"]: arg for arg in args}

# Trace target matrix SSA operands back to ame.mls.rm pointer arguments.
load_defs = {}
for match in re.finditer(
    r"(%[A-Za-z_.$][\w.$-]*)\s*=\s*ame\.mls\.rm\s+[^,]+,\s*(%[A-Za-z_.$][\w.$-]*)",
    body,
):
    load_defs[match.group(1)] = match.group(2)

input_ptr_to_reg = {}
for role, value in zip(operand_names, op_values):
    if role not in ("md", "ms1", "ms2"):
        continue
    if role not in fields:
        die(f"JSON fields is missing matrix operand {role}")
    reg = f"m{int(fields[role])}"
    if value in load_defs:
        ptr = load_defs[value]
        if ptr not in arg_by_name or arg_by_name[ptr]["kind"] != "ptr":
            die(f"ame.mls.rm pointer {ptr} is not a !llvm.ptr function argument")
        previous = input_ptr_to_reg.get(ptr)
        if previous is not None and previous != reg:
            die(f"pointer {ptr} is used as two different input registers: {previous}, {reg}")
        input_ptr_to_reg[ptr] = reg
    else:
        # An operand directly produced by ame.msettyp/undef needs no input data.
        typed_values = set(re.findall(
            r"(%[A-Za-z_.$][\w.$-]*)\s*=\s*ame\.msettyp\b", body
        ))
        if value not in typed_values:
            die(f"cannot trace matrix operand {role} ({value}) to ame.mls.rm or ame.msettyp")

# For md instructions the destination register is the single output. For pair
# instructions without md, the two matrix operands are written in ms1/ms2 order.
if "md" in operand_names:
    output_reg_nums = [int(fields["md"])]
else:
    output_reg_nums = [int(fields[name]) for name in operand_names if name in ("ms1", "ms2")]
if len(output_reg_nums) != 1 and len(output_reg_nums) != 2:
    die(f"cannot determine output registers from instruction operands {operand_names}")
output_reg_names = [f"m{number}" for number in output_reg_nums]
if not set(output_reg_names).issubset(set(output_regs)):
    die(f"JSON expect does not contain all target output registers {output_reg_names}; available outputs are {output_regs}")

store_ptrs = re.findall(
    r"\bame\.mss\.rm\s+[^,]+,\s*(%[A-Za-z_.$][\w.$-]*)", body
)
if len(store_ptrs) != len(output_reg_names):
    die(f"expected {len(output_reg_names)} ame.mss.rm stores, found {len(store_ptrs)}")
output_ptr_to_reg = {}
for ptr, reg in zip(store_ptrs, output_reg_names):
    if ptr not in arg_by_name or arg_by_name[ptr]["kind"] != "ptr":
        die(f"ame.mss.rm pointer {ptr} is not a !llvm.ptr function argument")
    if ptr in output_ptr_to_reg and output_ptr_to_reg[ptr] != reg:
        die(f"output pointer {ptr} maps to more than one register")
    output_ptr_to_reg[ptr] = reg

# Validate that each pointer argument participates in an explicit matrix load
# or store. This prevents silently passing dummy buffers to an unknown ABI.
for arg in args:
    if arg["kind"] == "ptr" and arg["name"] not in input_ptr_to_reg and arg["name"] not in output_ptr_to_reg:
        die(f"pointer argument {arg['name']} is not used by ame.mls.rm or ame.mss.rm")

# If one pointer is both loaded and stored, it must represent the same matrix
# register so one C buffer can safely serve as both input and output.
for ptr in set(input_ptr_to_reg) & set(output_ptr_to_reg):
    if input_ptr_to_reg[ptr] != output_ptr_to_reg[ptr]:
        die(f"pointer {ptr} is loaded as {input_ptr_to_reg[ptr]} but stored as {output_ptr_to_reg[ptr]}")

for ptr, reg in input_ptr_to_reg.items():
    if reg not in tiles:
        die(f"MLIR loads {reg} through {ptr}, but JSON tiles has no {reg}")

# Resolve the scalar rs1 operand, if this instruction has one.
scalar_arg_to_reg = {}
scalar_values = {}
for name, value in registers.items():
    if not re.fullmatch(r"a[0-7]", name):
        die(f"invalid scalar register key {name!r}")
    scalar_values[name] = to_int(value) & 0xffffffffffffffff

constant_defs = {}
for match in re.finditer(
    r"(%[A-Za-z_.$][\w.$-]*)\s*=\s*arith\.constant\s+(-?(?:0x[0-9a-fA-F]+|[0-9]+))\s*:\s*i64",
    body,
):
    constant_defs[match.group(1)] = to_int(match.group(2)) & 0xffffffffffffffff

for role, value in zip(operand_names, op_values):
    if role != "rs1":
        continue
    if "rs1" not in fields:
        die("instruction syntax uses rs1 but JSON fields has no rs1")
    scalar_number = int(fields["rs1"]) - 10
    if not 0 <= scalar_number <= 7:
        die(f"invalid rs1 field value {fields['rs1']!r}; expected 10..17")
    scalar_reg = f"a{scalar_number}"
    if value in constant_defs:
        if scalar_reg in scalar_values and scalar_values[scalar_reg] != constant_defs[value]:
            die(f"MLIR constant for {scalar_reg} is {constant_defs[value]}, JSON says {scalar_values[scalar_reg]}")
    elif value in arg_by_name and arg_by_name[value]["kind"] == "i64":
        scalar_arg_to_reg[value] = scalar_reg
        if scalar_reg not in scalar_values:
            die(f"probe scalar argument {value} maps to {scalar_reg}, but JSON registers has no value")
    else:
        die(f"cannot resolve scalar rs1 operand {value} to an i64 argument or arith.constant")

# No unaccounted scalar arguments are allowed.
for arg in args:
    if arg["kind"] == "i64" and arg["name"] not in scalar_arg_to_reg:
        die(f"i64 function argument {arg['name']} is not the target rs1 operand")

# Build pointer-to-buffer mapping. A pointer used for both load and store shares
# its initial input array; a store-only pointer gets a zeroed output array.
ptr_buffer = {}
input_array_for_reg = {}
output_array_for_reg = {}
for ptr, reg in input_ptr_to_reg.items():
    array = f"ztt_input_{reg}"
    if reg in input_array_for_reg and input_array_for_reg[reg] != array:
        die(f"multiple input buffers map to {reg}; explicit aliasing is ambiguous")
    input_array_for_reg[reg] = array
    ptr_buffer[ptr] = array
for ptr, reg in output_ptr_to_reg.items():
    if ptr in ptr_buffer:
        if input_ptr_to_reg[ptr] != reg:
            die(f"in-place pointer {ptr} has inconsistent matrix register")
        output_array_for_reg[reg] = ptr_buffer[ptr]
    else:
        array = f"ztt_output_{reg}"
        if reg in output_array_for_reg and output_array_for_reg[reg] != array:
            die(f"multiple output buffers map to {reg}; explicit aliasing is ambiguous")
        output_array_for_reg[reg] = array
        ptr_buffer[ptr] = array

# Emit temporary MLIR ownership helpers. The original handwritten probe remains
# unchanged; only this per-case copy is augmented.
if "@ame_test_acquire" in source or "@ame_test_release" in source:
    die("source already defines ame_test_acquire/ame_test_release")
last_brace = source.rfind("}")
if last_brace < 0:
    die("could not find the module closing brace")
helpers = """

  // Test-only AME ownership helpers. These are AME Dialect operations.
  func.func @ame_test_acquire() -> i64 {
    %ame_test_zero = arith.constant 0 : i64
    %ame_test_owner = ame.acquire %ame_test_zero : (i64) -> i64
    return %ame_test_owner : i64
  }

  func.func @ame_test_release() {
    ame.release : () -> ()
    return
  }
"""
wrapped = source[:last_brace] + helpers + source[last_brace:]
(out_dir / "input.with-ownership.mlir").write_text(wrapped, encoding="utf-8")

# C ABI for the handwritten probe follows the MLIR function argument order.
prototype_types = [arg["c_type"] for arg in args]
prototype = ", ".join(prototype_types) if prototype_types else "void"

lines = [
    "#include <stdint.h>",
    "#include <stdio.h>",
    "",
    "const char ztt_target[] = \"manual_dialect_probe\";",
    "const uint64_t ztt_expected_mcause = UINT64_MAX;",
    "",
    "extern uint64_t ame_test_acquire(void);",
    "extern void ame_test_release(void);",
    f"extern void {function_name}({prototype});",
    "",
]

for reg, array in sorted(input_array_for_reg.items(), key=lambda item: reg_num(item[0])):
    vals = words16(tiles[reg], f"tiles.{reg}")
    lines.append(f"_Alignas(16) static uint32_t {array}[16] = {{" + ", ".join(f"0x{x:08x}U" for x in vals) + "};")
for reg, array in sorted(output_array_for_reg.items(), key=lambda item: reg_num(item[0])):
    if array.startswith("ztt_output_"):
        lines.append(f"_Alignas(16) static uint32_t {array}[16] = {{0}};")
for reg in output_reg_names:
    vals = words16(expect[reg], f"expect.{reg}")
    lines.append(f"static const uint32_t ztt_expect_{reg}[16] = {{" + ", ".join(f"0x{x:08x}U" for x in vals) + "};")
lines.append(f"static const uint64_t ztt_expect_status = 0x{to_int(expect.get('amestatus', 0)) & 0xffffffffffffffff:016x}ULL;")
used_scalar_regs = sorted(set(scalar_arg_to_reg.values()), key=lambda name: int(name[1:]))
for scalar_reg in used_scalar_regs:
    value = scalar_values[scalar_reg]
    lines.append(f"static const uint64_t ztt_scalar_{scalar_reg} = 0x{value:016x}ULL;")
lines.extend([
    "",
    "static int check_words(const char *name, const uint32_t *actual, const uint32_t *want)",
    "{",
    "    int errors = 0;",
    "    for (unsigned i = 0; i < 16; ++i) {",
    "        if (actual[i] != want[i]) {",
    "            fprintf(stderr, \"FAIL %s[%u]: actual=0x%08x expected=0x%08x\\n\", name, i, actual[i], want[i]);",
    "            ++errors;",
    "        }",
    "    }",
    "    return errors;",
    "}",
    "",
    "int verify_generated(void)",
    "{",
    "    int errors = 0;",
    "    uint64_t owner = ame_test_acquire();",
    "    if ((owner & 1ULL) == 0) {",
    "        fprintf(stderr, \"FAIL AME acquire: owner result=0x%016llx\\n\", (unsigned long long)owner);",
    "        return 2;",
    "    }",
    "    uint64_t owner_csr = 0;",
    "    __asm__ volatile(\"csrr %0, 0xcc3\" : \"=r\"(owner_csr) :: \"memory\");",
    "    if ((owner_csr & 1ULL) == 0) {",
    "        fprintf(stderr, \"FAIL AME acquire: ameown CSR bit is not set (0x%016llx)\\n\", (unsigned long long)owner_csr);",
    "        ame_test_release();",
    "        return 2;",
    "    }",
    "    fprintf(stderr, \"PASS AME acquire (owner CSR=0x%016llx)\\n\", (unsigned long long)owner_csr);",
    "    __asm__ volatile(\"csrw 0x800, zero\" ::: \"memory\");",
])

call_args = []
for arg in args:
    if arg["kind"] == "ptr":
        call_args.append(ptr_buffer[arg["name"]])
    else:
        scalar_reg = scalar_arg_to_reg[arg["name"]]
        call_args.append(f"ztt_scalar_{scalar_reg}")
lines.append(f"    {function_name}({', '.join(call_args)});" if call_args else f"    {function_name}();")
lines.extend([
    "    __asm__ volatile(\"fence rw, rw\" ::: \"memory\");",
    "    uint64_t actual_status = 0;",
    "    __asm__ volatile(\"csrr %0, 0x800\" : \"=r\"(actual_status) :: \"memory\");",
    "    ame_test_release();",
    "    __asm__ volatile(\"fence rw, rw\" ::: \"memory\");",
    "    uint64_t owner_after = 0;",
    "    __asm__ volatile(\"csrr %0, 0xcc3\" : \"=r\"(owner_after) :: \"memory\");",
    "    if (owner_after & 1ULL) {",
    "        fprintf(stderr, \"FAIL AME release: owner bit remains set (0x%016llx)\\n\", (unsigned long long)owner_after);",
    "        ++errors;",
    "    } else {",
    "        fprintf(stderr, \"PASS AME release (owner CSR=0x%016llx)\\n\", (unsigned long long)owner_after);",
    "    }",
    "    if (actual_status != ztt_expect_status) {",
    "        fprintf(stderr, \"FAIL amestatus: actual=0x%016llx expected=0x%016llx\\n\", (unsigned long long)actual_status, (unsigned long long)ztt_expect_status);",
    "        ++errors;",
    "    } else {",
    "        fprintf(stderr, \"PASS amestatus=0x%016llx\\n\", (unsigned long long)actual_status);",
    "    }",
])
for reg in output_reg_names:
    lines.append(f"    errors += check_words(\"{reg}\", {output_array_for_reg[reg]}, ztt_expect_{reg});")
lines.extend([
    "    if (!errors) fprintf(stderr, \"PASS case\\n\");",
    "    return errors ? 1 : 0;",
    "}",
    "",
])
(out_dir / "check.c").write_text("\n".join(lines), encoding="utf-8")

mapping = [
    f"probe={function_name}",
    f"target=ame.{mnemonic}",
    "matrix_operands=" + ",".join(f"{role}:{value}" for role, value in zip(operand_names, op_values) if role in ("md", "ms1", "ms2")),
    "input_pointer_map=" + ",".join(f"{ptr}:{reg}" for ptr, reg in input_ptr_to_reg.items()),
    "output_pointer_map=" + ",".join(f"{ptr}:{reg}" for ptr, reg in output_ptr_to_reg.items()),
    "scalar_pointer_map=" + ",".join(f"{arg}:{reg}" for arg, reg in scalar_arg_to_reg.items()),
    f"json_before_helpers_ignored={len(case.get('before', []))}",
]
(out_dir / "mapping.txt").write_text("\n".join(mapping) + "\n", encoding="utf-8")
print("\n".join(mapping))
PY
}

# Run one instruction. Each stage has its own log and status in the summary.
run_one() {
    local index="$1" mnemonic="$2"
    local function_name="${mnemonic//./_}"
    local case_name="$(printf '%02d' "$index").${function_name}"
    local out="$BATCH_DIR/$case_name"
    local lower_dir="$out/lower"
    local mlir_file="" json_file=""
    local verify_rc="NA" lower_rc="NA" llc_rc="NA" asm_rc="NA" link_rc="NA" gem5_rc="NA"
    local intrinsic="NO" asm_match="NO" ownership_match="NO" status="FAIL"
    local asm="$out/manual-dialect.s" asm_for_clang="$out/manual-dialect.clang.s" obj="$out/manual-dialect.o" elf="$out/probe.elf"

    mkdir -p "$out"
    echo "------------------------------------------------------------"
    printf '[%02d/20] %s\n' "$index" "$mnemonic"
    echo "------------------------------------------------------------"

    if mlir_file="$(resolve_mlir "$mnemonic")"; then
        echo "[SOURCE] $mlir_file"
    else
        local rc=$?
        status="MISSING_MLIR"
        [[ "$rc" == 2 ]] && status="AMBIGUOUS_MLIR"
        echo "[FAIL] Cannot resolve a unique hand-written MLIR source for $mnemonic"
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    if json_file="$(resolve_case "$mnemonic")"; then
        echo "[DATA] $json_file"
    else
        status="JSON_CASE_ERROR"
        echo "[FAIL] Cannot resolve one JSON data case for $mnemonic"
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    if ! prepare_case "$mlir_file" "$json_file" "$mnemonic" "$out" >"$out/prepare.log" 2>&1; then
        status="PREPARE_FAIL"
        tail -60 "$out/prepare.log" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi
    cat "$out/mapping.txt"

    if bash "$PILOT_RUN" verify "$out/input.with-ownership.mlir" >"$out/verify.log" 2>&1; then
        verify_rc=0
        echo "[PASS] Buddy MLIR verify (including ownership helpers)"
    else
        verify_rc=$?
        status="VERIFY_FAIL"
        tail -60 "$out/verify.log" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    if bash "$PILOT_RUN" lower "$out/input.with-ownership.mlir" "$lower_dir" >"$out/lower-wrapper.log" 2>&1; then
        lower_rc=0
        echo "[PASS] AME Dialect -> LLVM IR"
    else
        lower_rc=$?
        status="LOWER_FAIL"
        tail -60 "$out/lower-wrapper.log" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    if [[ -s "$lower_dir/buddy.ll" ]] && grep -Fq "@llvm.riscv.ztt.${mnemonic}" "$lower_dir/buddy.ll"; then
        intrinsic="YES"
        echo "[PASS] LLVM IR contains llvm.riscv.ztt.${mnemonic}"
    else
        status="INTRINSIC_MISSING"
        grep -nE 'llvm\.riscv\.(ztt|buddy)\.' "$lower_dir/buddy.ll" 2>/dev/null | head -40 || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    if ! grep -Fq '@ame_test_acquire' "$lower_dir/buddy.ll" || ! grep -Fq '@ame_test_release' "$lower_dir/buddy.ll"; then
        status="OWNERSHIP_IR_MISSING"
        echo "[FAIL] ownership helper functions missing from buddy.ll"
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    (
        ulimit -c 0
        timeout "$LLC_TIMEOUT" "$BUDDY_BIN/buddy-llc" \
            "$lower_dir/buddy.ll" \
            -filetype=asm \
            -mtriple=riscv64 \
            -target-abi=lp64d \
            -mattr="$BUDDY_MATTR" \
            -o "$asm"
    ) >"$out/llc.log" 2>&1
    llc_rc=$?
    if [[ "$llc_rc" != 0 || ! -s "$asm" ]]; then
        status="LLC_FAIL"
        tail -80 "$out/llc.log" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    if grep -nF -- "$mnemonic" "$asm" >"$out/target-asm.txt"; then
        asm_match="YES"
    else
        status="TARGET_ASM_MISSING"
        echo "[FAIL] target mnemonic missing from Buddy assembly"
        tail -80 "$asm" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    if grep -q 'ame.acquire' "$asm" && grep -q 'ame.release' "$asm"; then
        ownership_match="YES"
        echo "[PASS] Buddy assembly contains ame.acquire and ame.release"
    else
        status="OWNERSHIP_ASM_MISSING"
        echo "[FAIL] ame.acquire/ame.release missing from Buddy assembly"
        grep -nE 'ame\.(acquire|release)' "$asm" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    # Buddy's backend currently emits an XAME-named RISC-V arch attribute
    # (xame0p6), while the AME Clang assembler in AME_gem5 enables the same
    # instruction family through its BOSC-ZTT target spelling. Keeping that
    # foreign .attribute 5 line makes Clang reject xame and then treat the
    # following ZTT/AME mnemonics as disabled. Remove ONLY that metadata line
    # from a temporary copy; the command-line -march below remains the source
    # of truth for the assembler's enabled features. The original Buddy output
    # is preserved unchanged as manual-dialect.s for auditability.
    if grep -Eq '^[[:space:]]*\.attribute[[:space:]]+5[[:space:]]*,' "$asm"; then
        sed -E '/^[[:space:]]*\.attribute[[:space:]]+5[[:space:]]*,/d' \
            "$asm" > "$asm_for_clang"
        echo "[INFO] Removed Buddy XAME .attribute 5 from temporary Clang assembly copy"
    else
        cp "$asm" "$asm_for_clang"
        echo "[INFO] No XAME .attribute 5 found; using Buddy assembly unchanged"
    fi

    # Assemble Buddy's own selected instruction with the AME Clang target
    # configuration. The target instruction is not regenerated from JSON.
    if "$CLANG" \
        --target=riscv64-unknown-elf \
        -march=rv64gcv_boscztt \
        -mboscztt-profile=ame-gem5 \
        -mabi=lp64d \
        -c "$asm_for_clang" -o "$obj" >"$out/assemble.log" 2>&1; then
        asm_rc=0
        echo "[PASS] Buddy assembly -> RISC-V object"
    else
        asm_rc=$?
        status="ASSEMBLE_FAIL"
        tail -80 "$out/assemble.log" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    common_flags=(
        --target=riscv64-unknown-elf
        -march=rv64gcv_boscztt
        -mboscztt-profile=ame-gem5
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
        -I"$RUNTIME/include"
        -I"$ISA_DIR"
        -I"$out"
    )
    link_flags=(
        -fuse-ld=lld
        -nostdlib
        -static
        -Wl,-T,"$RUNTIME/link.ld"
        -Wl,--gc-sections
        -Wl,--build-id=none
    )

    if "$CLANG" \
        "${common_flags[@]}" \
        "$RUNTIME/crt0.S" \
        "$RUNTIME/runtime.c" \
        "$ISA_DIR/main.c" \
        "$ISA_DIR/trap.S" \
        "$out/check.c" \
        "$obj" \
        "${link_flags[@]}" \
        -o "$elf" >"$out/link.log" 2>&1; then
        link_rc=0
        echo "[PASS] ELF linked"
    else
        link_rc=$?
        status="LINK_FAIL"
        tail -100 "$out/link.log" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    if ! "$LLVM_OBJDUMP" -d --mattr=+boscztt,+boscztt-ame-gem5 "$elf" >"$out/probe.dis" 2>"$out/objdump.log"; then
        status="OBJDUMP_FAIL"
        tail -60 "$out/objdump.log" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi
    if ! grep -q "$mnemonic" "$out/probe.dis"; then
        status="ELF_TARGET_MISSING"
        echo "[FAIL] final ELF does not contain $mnemonic"
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi
    if ! grep -q 'ame.acquire' "$out/probe.dis" || ! grep -q 'ame.release' "$out/probe.dis"; then
        status="ELF_OWNERSHIP_MISSING"
        echo "[FAIL] final ELF does not contain both ownership instructions"
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    cmdline="$(python3 -c 'import shlex,sys; print(shlex.quote(sys.argv[1]))' "$elf")"
    debug_args=()
    if [[ "$ZTT_TRACE" == 1 ]]; then
        debug_args=(--debug-flags=Exec --debug-file=exec.log)
    fi

    if timeout "$ZTT_TIMEOUT" \
        "$GEM5" \
        -d "$out/m5out" \
        "${debug_args[@]}" \
        "$AME_GEM5/example/ame_config.py" \
        --cpu minor \
        --mem-size 128MiB \
        --cmd "$cmdline" \
        2>&1 | tee "$out/run.log"; then
        gem5_rc=0
    else
        gem5_rc=$?
    fi

    if [[ "$gem5_rc" != 0 ]]; then
        status="GEM5_FAIL"
        echo "[FAIL] AME-gem5 execution (exit=$gem5_rc)"
        tail -100 "$out/run.log" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    if ! grep -Fxq 'PASS case' "$out/run.log"; then
        status="NO_GUEST_PASS"
        echo "[FAIL] gem5 exited successfully but guest did not print PASS case"
        tail -100 "$out/run.log" || true
        goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
        return
    fi

    status="PASS"
    echo "[PASS] Handwritten AME Dialect -> Buddy Backend -> ELF -> AME-gem5: $mnemonic"
    goto_summary "$index" "$mnemonic" "$status" "$verify_rc" "$lower_rc" "$intrinsic" "$llc_rc" "$asm_rc" "$link_rc" "$gem5_rc" "$mlir_file" "$json_file" "$out"
}

goto_summary() {
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$1" "$2" "$3" "$4" "$5" "$6" "$7" "$8" "$9" "${10}" "${11}" "${12}" "${13}" \
        >> "$SUMMARY"
}

# Optional positional arguments select a subset, e.g.:
#   ./run_manual_dialect_gem5_r7.sh mrowshift.ew.x mcolzip.ew
if (( $# > 0 )); then
    SELECTED=()
    for requested in "$@"; do
        found=0
        for candidate in "${R7_INSNS[@]}"; do
            if [[ "$requested" == "$candidate" ]]; then
                SELECTED+=("$requested")
                found=1
                break
            fi
        done
        (( found == 1 )) || fail_setup "Unknown R7 instruction: $requested"
    done
else
    SELECTED=("${R7_INSNS[@]}")
fi

PASS_COUNT=0
FAIL_COUNT=0
MISSING_COUNT=0

# Each case is isolated so a failure does not hide later results.
for index in "${!SELECTED[@]}"; do
    mnemonic="${SELECTED[$index]}"
    number=$((index + 1))
    run_one "$number" "$mnemonic"
    last_status=$(tail -n 1 "$SUMMARY" | awk -F '\t' '{print $3}')
    case "$last_status" in
        PASS) PASS_COUNT=$((PASS_COUNT + 1)) ;;
        MISSING_MLIR|AMBIGUOUS_MLIR|JSON_CASE_ERROR) MISSING_COUNT=$((MISSING_COUNT + 1)) ;;
        *) FAIL_COUNT=$((FAIL_COUNT + 1)) ;;
    esac
done

echo "============================================================"
echo " MANUAL AME DIALECT -> AME-gem5 R7 SUMMARY"
echo "============================================================"
echo "Total:   ${#SELECTED[@]}"
echo "PASS:    $PASS_COUNT"
echo "FAIL:    $FAIL_COUNT"
echo "MISSING: $MISSING_COUNT"
echo "Summary: $SUMMARY"
echo "Results: $BATCH_DIR"
echo "============================================================"

if (( FAIL_COUNT > 0 || MISSING_COUNT > 0 )); then
    exit 1
fi
exit 0
