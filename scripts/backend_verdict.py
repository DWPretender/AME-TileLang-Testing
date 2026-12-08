"""Function-level verdicts for v1.1 §14.3, excluding alignment padding."""
import re

VERDICTS = ("IDENTICAL", "SAME_INSNS_DIFF_WORDS", "SAME_LENGTH_DIFFERENT", "DIFFERENT_LENGTH")
LABEL = re.compile(r"^\s*[0-9a-f]+ <(.+)>:\s*$")
INSN = re.compile(r"^\s*[0-9a-f]+:\s+([0-9a-f]+)\s+(.+)$")


def function_words(disassembly, sizes):
    """Read sized functions from llvm-objdump output; local labels are not function boundaries."""
    code = {}
    current = None
    remaining = 0
    for line in disassembly.splitlines():
        label = LABEL.fullmatch(line)
        if label and label[1] in sizes:
            current = label[1]
            if current in code or remaining:
                raise ValueError(f"duplicate or incomplete function before {current}")
            code[current] = []
            remaining = sizes[current]
        elif remaining and (insn := INSN.fullmatch(line)):
            raw = bytes.fromhex(insn[1])[::-1]
            remaining -= len(raw)
            if remaining < 0:
                raise ValueError(f"instruction crosses the end of {current}")
            text = insn[2].split("#", 1)[0].strip()
            if not text or text.startswith("<unknown>"):
                raise ValueError(f"objdump could not decode an instruction in {current}")
            # Symbol annotations are displayed by objdump and are not operands.
            text = re.sub(r"\s*<[^>]+>", "", text)
            code[current].append((raw, " ".join(text.split())))
    if remaining or code.keys() != sizes.keys():
        raise ValueError("disassembly is missing sized function bytes")
    return code


def classify(buddy, ruyi):
    """Use byte equality first, then length/count, then disassembled instruction text."""
    if not buddy or buddy.keys() != ruyi.keys():
        raise ValueError("no matching function set")
    verdict = 0
    for name, lhs in buddy.items():
        rhs = ruyi[name]
        left = b"".join(raw for raw, _ in lhs)
        right = b"".join(raw for raw, _ in rhs)
        if left == right:
            continue
        if len(left) != len(right) or len(lhs) != len(rhs):
            return "DIFFERENT_LENGTH"
        same_insns = [text for _, text in lhs] == [text for _, text in rhs]
        verdict = max(verdict, 1 if same_insns else 2)
    return VERDICTS[verdict]


def self_test():
    lhs = bytes.fromhex("13051500"), "addi a0, a0, 1"
    rhs = bytes.fromhex("93851500"), "addi a1, a1, 1"
    base = {"probe": [lhs, rhs]}
    return {
        "unchanged": classify(base, base) == "IDENTICAL",
        "operand": classify(base, {"probe": [(bytes.fromhex("13052500"), "addi a0, a0, 2"), rhs]})
        == "SAME_LENGTH_DIFFERENT",
        "deletion": classify(base, {"probe": [rhs]}) == "DIFFERENT_LENGTH",
        "bytes_only": classify(base, {"probe": [(bytes.fromhex("13051580"), lhs[1]), rhs]})
        == "SAME_INSNS_DIFF_WORDS",
        "reorder": classify(base, {"probe": [rhs, lhs]}) == "SAME_LENGTH_DIFFERENT",
    }
