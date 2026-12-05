"""Generate the AME Dialect kernel and checker data for one Ztt JSON case.

The JSON case model is register based (md/ms1/ms2 numbers, scalar a0..a7,
optional ``before`` helpers). This script turns it into SSA form for the
Buddy-MLIR ZTT v0.6 AME dialect:

* every M register in ``tiles`` is loaded with ``ame.mls.rm`` into an SSA value,
* every ``before`` helper is emitted into a separate ``ame_before`` function so
  the target mnemonic appears exactly once inside ``ame_case``,
* the target instruction becomes one ``ame.<mnemonic>`` operation whose old
  destination is the current SSA value of ``md``,
* every expected M register is stored with ``ame.mss.rm``.

Matrices are 4x4 on the gem5 profile. Every M register is typed independently
from the JSON ``types`` table (i32 data, u32 index). The static SSA type only
carries the 32-bit width; signedness is a runtime descriptor, so each register
gets its own ``ame.msettyp`` constant:
    i32 -> 0x40000020   (bit 30 selects signed integers, low field 32)
    u32 -> 0x00000020   (unsigned, low field 32)
This mirrors the TYPES table of the direct-instruction route so both routes set
identical architectural descriptors for the same JSON.
"""

import argparse
import csv
import json
from pathlib import Path
import re
import sys

# Runtime datatype descriptors (same encoding as isa/case_recipe.py).
DESCRIPTORS = {"i32": 0x40000020, "u32": 0x20}


def fail(message):
    raise SystemExit(f"case file error: {message}")


def to_int(value):
    """Accept JSON numbers or strings such as "0x40000020"."""
    if isinstance(value, bool):
        fail(f"{value!r} is not an integer")
    if isinstance(value, str):
        return int(value, 0)
    if type(value) is int:
        return value
    fail(f"{value!r} is not an integer")


def words(value, count=16, dtype="i32"):
    """Return 16 raw 32-bit words. i32 accepts signed range, u32 full 0..2^32."""
    if not isinstance(value, list) or len(value) != count:
        fail(f"expected {count} 32-bit words")
    lo, hi = (-(1 << 31), 1 << 31) if dtype == "i32" else (0, 1 << 32)
    result = []
    for item in value:
        number = to_int(item)
        if not lo <= number < hi:
            fail(f"{item!r} does not fit {dtype}")
        result.append(number)
    return result


def descriptor(dtype):
    """Runtime datatype descriptor for a JSON type name."""
    if isinstance(dtype, str) and dtype in DESCRIPTORS:
        return DESCRIPTORS[dtype]
    if isinstance(dtype, str) and dtype not in DESCRIPTORS:
        fail(f"unsupported matrix type {dtype!r}; supported: {', '.join(sorted(DESCRIPTORS))}")
    return to_int(dtype)


def mreg(name):
    if not isinstance(name, str) or not re.fullmatch(r"m(?:[0-9]|[12][0-9]|3[01])", name):
        fail(f"invalid M register {name!r}")
    return int(name[1:])


def scalar(name):
    if not isinstance(name, str) or not re.fullmatch(r"a[0-7]", name):
        fail(f"invalid scalar register {name!r}")
    return int(name[1:])


def inventory():
    path = Path(__file__).resolve().parent.parent / "isa/instructions.csv"
    with path.open(encoding="utf-8", newline="") as stream:
        return {row["instruction"]: row["syntax"] for row in csv.DictReader(stream)}


def operands(instruction):
    """Return the operand names in assembly order, e.g. ['md', 'rs1', 'ms2']."""
    syntax = inventory().get(instruction)
    if syntax is None:
        fail(f"unknown instruction {instruction!r}")
    names = re.findall(r"\b(md|ms1|ms2|rs1)\b", syntax.split(" ", 1)[-1])
    if not names:
        fail(f"{instruction} has no operand fields")
    return names


class Kernel:
    def __init__(self):
        self.body = []
        self.before = []
        self.temp = 0

    def fresh(self):
        self.temp += 1
        return f"%v{self.temp}"

    def emit(self, line):
        self.body.append(line)

    def op(self, instruction, fields, regs, scalars, target):
        """Emit one AME operation; ``regs`` maps register numbers to SSA values."""
        names = operands(instruction)
        types, values, written = [], [], []
        for name in names:
            if name == "rs1":
                key = scalar_number(fields, name)
                if key not in scalars:
                    fail(f"{instruction} reads a{key} but registers does not define it")
                values.append(scalars[key])
                types.append("i64")
                continue
            number = m_number(fields, name)
            if number not in regs:
                fail(f"{instruction} reads m{number} before it is defined")
            values.append(regs[number])
            types.append("!m")
            if name != "md" and "md" not in names:
                written.append(number)
        md = m_number(fields, "md") if "md" in names else None
        if md is not None:
            if md not in regs:
                fail(f"{instruction} writes m{md} before it is defined")
            written = [md]
        result_type = "!m" if md is not None else "!pair"
        out = self.fresh()
        sink = self.emit if target else self.before.append
        if not target and md is None:
            fail("before helpers must write a destination register")
        sink(f"    {out} = ame.{instruction} {', '.join(values)} : "
             f"({', '.join(types)}) -> {result_type}")
        if md is not None:
            regs[md] = out
        else:
            first = self.fresh()
            second = self.fresh()
            sink(f"    {first} = llvm.extractvalue {out}[0] : !pair")
            sink(f"    {second} = llvm.extractvalue {out}[1] : !pair")
            regs[written[0]] = first
            regs[written[1]] = second
        return out


def m_number(fields, name):
    if name not in fields:
        fail(f"fields is missing {name}")
    value = fields[name]
    if type(value) is not int or not 0 <= value <= 31:
        fail(f"field {name}={value!r} is not an M register number")
    return value


def scalar_number(fields, name):
    if name not in fields:
        fail(f"fields is missing {name}")
    value = fields[name]
    if type(value) is not int or not 10 <= value <= 17:
        fail(f"field {name}={value!r} is not a scalar register number 10..17")
    return value - 10


def build(case):
    instruction = case["instruction"]
    fields = case.get("fields", {})
    types = case.get("types", {})
    tiles = case.get("tiles", {})
    expect = case.get("expect", {})
    registers = case.get("registers", {})
    before = case.get("before", [])
    if case.get("expect_trap") is not None:
        fail("trap cases are not supported on the AME Dialect route")
    if case.get("acquire", True) is False:
        fail("the kernel always acquires the AME")
    if case.get("buffers") or case.get("after") or case.get("csrs"):
        fail("buffers, after and csrs are not supported on the AME Dialect route")
    # Each M register carries its own runtime descriptor from the JSON types.
    # Static SSA width stays 32-bit; signedness is the descriptor only.
    descriptors = {}
    for name, dtype in types.items():
        mreg(name)
        descriptors[mreg(name)] = descriptor(dtype)
    for name in list(tiles) + [k for k in expect if k != "amestatus"]:
        if mreg(name) not in descriptors:
            fail(f"{name} has no entry in types")
    for name in expect:
        if name == "amestatus":
            continue
        if name not in tiles:
            fail(f"expected {name} has no initial tile")

    scalars = {}
    for name, value in registers.items():
        if isinstance(value, dict):
            fail("buffer-backed scalars are not supported on the AME Dialect route")
        number = scalar(name)
        if number in scalars:
            fail(f"duplicate register {name}")
        number_value = to_int(value)
        if not -(1 << 63) <= number_value < 1 << 64:
            fail(f"register {name}={value!r} does not fit 64 bits")
        scalars[number] = number_value
    scalar_numbers = sorted(scalars)
    scalar_args = [f"%a{n}: i64" for n in scalar_numbers]
    scalar_map = {n: f"%a{n}" for n in scalar_numbers}

    inputs = sorted(tiles, key=mreg)
    outputs = sorted((k for k in expect if k != "amestatus"), key=mreg)
    ptr_args = [f"%in{mreg(name)}: !llvm.ptr" for name in inputs]
    ptr_args += [f"%out{mreg(name)}: !llvm.ptr" for name in outputs]

    kernel = Kernel()
    regs = {}
    const_lines = []
    for name in inputs:
        number = mreg(name)
        seed = kernel.fresh()
        config = kernel.fresh()
        value = kernel.fresh()
        desc = descriptors[number]
        # Keep the base i32 cases byte-identical: one shared %signed_i32 constant.
        cname = "%signed_i32"
        if desc != DESCRIPTORS["i32"]:
            cname = f"%desc_m{number}"
            const_lines.append(f"    {cname} = arith.constant {desc} : i64")
        kernel.emit(f"    {seed} = llvm.mlir.undef : !m")
        kernel.emit(f"    {config} = ame.msettyp {seed}, {cname} : (!m, i64) -> !m")
        kernel.emit(f"    {value} = ame.mls.rm {config}, %in{number} : (!m, !llvm.ptr) -> !m")
        regs[number] = value

    if before:
        # Helpers run in their own function so the target mnemonic appears once.
        # They take every M register they touch (old destinations included) and
        # return the one register the helpers write.
        written = sorted({m_number(helper[1], "md") for helper in before if "md" in operands(helper[0])})
        if not written:
            fail("before helpers must write a destination register")
        touched = sorted({m_number(helper[1], name) for helper in before
                          for name in operands(helper[0]) if name != "rs1"})
        missing = [n for n in touched if n not in regs]
        if missing:
            fail(f"before helpers touch m{missing[0]} before it is defined")
        helper_regs = {n: f"%m{n}" for n in touched}
        for helper in before:
            kernel.op(helper[0], helper[1], helper_regs, scalar_map, target=False)
        result = helper_regs[written[-1]]
        call_args = [f"%m{n}: !m" for n in touched] + scalar_args
        call_types = ", ".join(["!m"] * len(touched) + ["i64"] * len(scalar_args))
        call_values = [regs[n] for n in touched] + [scalar_map[n] for n in scalar_numbers]
        kernel.emit(f"    %before = func.call @ame_before({', '.join(call_values)}) : ({call_types}) -> !m")
        if len(written) != 1:
            fail("only before helpers writing one register are supported")
        regs[written[0]] = "%before"
        before_fn = "\n".join([
            "  func.func @ame_before(" + ", ".join(call_args) + ") -> !m {",
            *kernel.before,
            f"    return {result} : !m",
            "  }",
        ])
    else:
        before_fn = ""

    kernel.op(instruction, fields, regs, scalar_map, target=True)
    for name in outputs:
        number = mreg(name)
        kernel.emit(f"    ame.mss.rm {regs[number]}, %out{number} : (!m, !llvm.ptr) -> ()")

    signature = ", ".join(ptr_args + scalar_args)
    mlir = "\n".join([
        "// Generated by ame/gen_case.py from a Ztt JSON case. Do not edit.",
        f"// Target: {instruction}",
        "!m = !llvm.target<\"riscv.ztt.matrix\", i32, 4, 4>",
        "!pair = !llvm.struct<(!m, !m)>",
        "",
        "module {",
        "  func.func @ame_case(" + signature + ") -> i64 {",
        "    %zero64 = arith.constant 0 : i64",
        "    %one64 = arith.constant 1 : i64",
        f"    %signed_i32 = arith.constant {DESCRIPTORS['i32']} : i64",
        *const_lines,
        "    %owner = ame.acquire %zero64 : (i64) -> i64",
        "    %owned_bit = arith.andi %owner, %one64 : i64",
        "    %owned = arith.cmpi ne, %owned_bit, %zero64 : i64",
        "    %status = scf.if %owned -> (i64) {",
        "      llvm.inline_asm has_side_effects \"csrw amestatus, zero\", \"~{memory}\" : () -> ()",
        *kernel.body,
        "      %st = llvm.inline_asm has_side_effects \"csrr $0, amestatus\", \"=r,~{memory}\" : () -> i64",
        "      ame.release : () -> ()",
        "      scf.yield %st : i64",
        "    } else {",
        "      scf.yield %owner : i64",
        "    }",
        "    return %status : i64",
        "  }",
        before_fn,
        "}",
        "",
    ])
    return mlir, inputs, outputs, scalar_numbers, tiles, expect, scalars, types


def header(inputs, outputs, scalar_numbers, tiles, expect, scalars, types, instruction):
    lines = ["/* Generated by ame/gen_case.py. Do not edit. */",
             "#include <stdint.h>", "",
             f'#define ZTT_INSTRUCTION "{instruction}"', ""]
    for name in inputs:
        values = ", ".join(str(w & 0xFFFFFFFF) + "U" for w in words(tiles[name], dtype=types[name]))
        lines.append(f"_Alignas(16) static const uint32_t ztt_input_{mreg(name)}[16] = {{{values}}};")
    for name in outputs:
        lines.append(f"_Alignas(16) static uint32_t ztt_output_{mreg(name)}[16];")
    for n in scalar_numbers:
        lines.append(f"static const uint64_t ztt_scalar_{n} = {scalars[n] & 0xFFFFFFFFFFFFFFFF}ULL;")
    lines.append(f"static const uint64_t ztt_expect_status = {to_int(expect.get('amestatus', 0)) & 0xFFFFFFFFFFFFFFFF}ULL;")
    lines.append("")
    lines.append("static const struct { const char *name; const uint32_t *actual; const uint32_t *want; } ztt_want[] = {")
    for name in outputs:
        values = ", ".join(str(w & 0xFFFFFFFF) + "U" for w in words(expect[name], dtype=types[name]))
        lines.append(f'    {{"{name}", ztt_output_{mreg(name)}, (const uint32_t[]){{{values}}}}},')
    lines.append("};")
    lines.append(f"#define ZTT_WANT_COUNT {len(outputs)}")
    # The kernel signature varies per case; generate the exact extern and a
    # wrapper so the C checker never needs to know the operand layout.
    scalar_types = ["uint64_t"] * len(scalar_numbers)
    lines.append("")
    lines.append("extern uint64_t ame_case(" + ", ".join(
        ["const uint32_t *"] * len(inputs) + ["uint32_t *"] * len(outputs) + scalar_types) + ");")
    lines.append("")
    lines.append("static uint64_t run_case(void)")
    lines.append("{")
    lines.append("    return ame_case(" + ", ".join(
        [f"ztt_input_{mreg(n)}" for n in inputs] +
        [f"ztt_output_{mreg(n)}" for n in outputs] +
        [f"ztt_scalar_{n}" for n in scalar_numbers]) + ");")
    lines.append("}")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    try:
        case = json.loads(args.case.read_text(encoding="utf-8"))
        if not isinstance(case, dict) or "instruction" not in case:
            fail("expected a JSON object with an instruction")
        mlir, *rest = build(case)
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        fail(error)
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "case.mlir").write_text(mlir, encoding="utf-8")
    (args.out / "case_data.h").write_text(header(*rest, case["instruction"]), encoding="utf-8")


if __name__ == "__main__":
    main()
