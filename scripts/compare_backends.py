#!/usr/bin/env python3
"""Phase 1: compare Buddy-LLVM and Ruyi-LLVM (XAME) object files, per probe.

Inputs are the two objects already produced by scripts/run_dtype_probe.sh from
the SAME buddy.ll:
    <probe>/buddy.o   old-Ruyi clang assembling buddy-llc's asm  (see run_dtype_probe.sh)
    <probe>/ruyi.o    new Ruyi clang assembling its own asm, from the same .ll

Method (independent of any disassembler for the verdict):
  1. Parse both ELF64 relocatable objects with the standard library only and
     extract the raw bytes of every code section (SHF_EXECINSTR: .text).
     .eh_frame (CFI, present in the Buddy .o and absent from the Ruyi .o) and
     non-alloc metadata are not instructions and are excluded.
  2. Compare the code bytes unit by unit (low 2 bits == 11 => a 32-bit RISC-V
     instruction, otherwise a 16-bit compressed instruction).  Section set,
     size and every unit must be equal for IDENTICAL.
  3. Verdicts: IDENTICAL | DIFF_WORDS (same size, >= 1 differing unit) |
     DIFF_SIZE | ONLY_BUDDY | ONLY_RUYI | MISSING_OBJECT.
  4. Readable evidence: the old-Ruyi llvm-objdump is the only disassembler on
     this machine that accepts BOTH objects (the new-Ruyi llvm-objdump rejects
     Buddy's .o: "extension 'b' is missing version number" in
     .riscv.attributes).  It is used for <probe>/{buddy,ruyi}.words only, never
     for the verdict.

Self-test: (a) synthetic byte strings check that the comparator catches a
single flipped unit, a length change, a missing/extra section and a
compressed-vs-wide encoding difference, and that identical inputs give
IDENTICAL; (b) MUTATION CHECK ON A REAL OBJECT: a copy of the first probe's
buddy.o is rewritten with one flipped instruction word and must be reported as
DIFF_WORDS, while a byte-identical copy must be IDENTICAL.  The self-test
result is stored in the JSON so a later reader can see the comparator was
validated on this run (task spec 14.3 / G3).

Outputs (results/phase1_dtype_probe/run/):
    backend_compare.json   header (method, verdicts, self_test) + entries
    backend_compare.txt    human-readable table
    <probe>/buddy.words, <probe>/ruyi.words   (objdump text; evidence only)
Nothing outside the new workspace is written.  Toolchains are not modified.
"""
import argparse
import csv
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
OLD_OBJDUMP = "/home/dw/AME_gem5-ztt/toolchain/install/bin/llvm-objdump"
OD_MATTR = "+boscztt,+boscztt-ame-gem5"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _elf64_sections(data, path):
    """ELF64 little-endian bytes -> [(name, sh_type, sh_flags, offset, size)]."""
    if data[:4] != b"\x7fELF":
        raise ValueError("%s: not an ELF file" % path)
    if data[4] != 2 or data[5] != 1:
        raise ValueError("%s: expected ELF64 little-endian" % path)
    e_shoff, = struct.unpack_from("<Q", data, 0x28)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 0x3A)
    hdrs = [struct.unpack_from("<IIQQQQIIQQ", data, e_shoff + i * e_shentsize) for i in range(e_shnum)]
    strtab_off, strtab_size = hdrs[e_shstrndx][4], hdrs[e_shstrndx][5]
    strtab = data[strtab_off:strtab_off + strtab_size]

    def name(off):
        return strtab[off:strtab.index(b"\x00", off)].decode()

    return [(name(h[0]), h[1], h[2], h[4], h[5]) for h in hdrs]


def elf_code_sections(path):
    """{section_name: bytes} for SHF_EXECINSTR (0x4) sections with data."""
    with open(path, "rb") as f:
        data = f.read()
    out = {}
    for name, sh_type, sh_flags, off, size in _elf64_sections(data, path):
        if sh_type == 8 or size == 0 or not (sh_flags & 0x4):   # SHT_NOBITS / empty / not code
            continue
        out[name] = data[off:off + size]
    return out


def riscv_units(b):
    """Split RISC-V code bytes into (offset, bytes) units.  Low two bits 11 =>
    a 32-bit instruction, otherwise a 16-bit compressed instruction."""
    units, i, n = [], 0, len(b)
    while i < n:
        if i + 4 <= n and (b[i] & 3) == 3:
            units.append((i, b[i:i + 4]))
            i += 4
        elif i + 2 <= n:
            units.append((i, b[i:i + 2]))
            i += 2
        else:                                   # trailing odd byte: keep it visible
            units.append((i, b[i:i + 1]))
            i += 1
    return units


def compare_sections(a, b):
    """a, b: {section: bytes}.  Returns (verdict, detail)."""
    only_a, only_b = sorted(set(a) - set(b)), sorted(set(b) - set(a))
    if only_a or only_b:
        verdict = "ONLY_BUDDY" if not only_b else ("ONLY_RUYI" if not only_a else "DIFF_SECTIONS")
        return verdict, "sections only in buddy=%s only in ruyi=%s" % (only_a, only_b)
    verdict, detail = "IDENTICAL", []
    for sec in sorted(a):
        ba, bb = a[sec], b[sec]
        if ba == bb:
            detail.append("%s:%d bytes equal" % (sec, len(ba)))
            continue
        if len(ba) != len(bb):
            verdict = "DIFF_SIZE"
            detail.append("%s:size %d vs %d" % (sec, len(ba), len(bb)))
            continue
        ua, ub = riscv_units(ba), riscv_units(bb)
        diffs = [(ua[k][0], ua[k][1].hex(), ub[k][1].hex()) for k in range(min(len(ua), len(ub))) if ua[k][1] != ub[k][1]]
        if verdict == "IDENTICAL":
            verdict = "DIFF_WORDS"
        detail.append("%s:%d/%d units differ, first@%s" % (sec, len(diffs), len(ua), diffs[:4]))
    return verdict, "; ".join(detail)


def elf_functions(path):
    """{symbol: bytes} for the STT_FUNC symbols of an ELF64 relocatable object.

    The bytes are exactly st_size long, i.e. WITHOUT the inter-function
    alignment padding that compare_sections() keeps.  The two backends align
    functions differently (Buddy-llc: 4 bytes, inserts a 2-byte `nop`; Ruyi:
    2 bytes), so a multi-function object can be DIFF_SIZE at section level
    while every instruction is identical (D-039).
    """
    with open(path, "rb") as f:
        data = f.read()
    if data[:4] != b"\x7fELF" or data[4] != 2 or data[5] != 1:
        raise ValueError("%s: not an ELF64 little-endian file" % path)
    e_shoff, = struct.unpack_from("<Q", data, 0x28)
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", data, 0x3A)
    hdrs = [struct.unpack_from("<IIQQQQIIQQ", data, e_shoff + i * e_shentsize) for i in range(e_shnum)]
    funcs = {}
    for h in hdrs:
        if h[1] != 2:                                   # SHT_SYMTAB
            continue
        strtab = data[hdrs[h[6]][4]:hdrs[h[6]][4] + hdrs[h[6]][5]]      # sh_link -> strtab section
        entsize = h[9] or 24
        for k in range(h[5] // entsize):
            st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from("<IBBHQQ", data, h[4] + k * entsize)
            if (st_info & 0xf) != 2 or st_size == 0 or st_shndx >= e_shnum:   # STT_FUNC, sized, defined
                continue
            sym = strtab[st_name:strtab.index(b"\x00", st_name)].decode()
            if h[1] == 2 and hdrs[st_shndx][1] == 8:                     # function in a NOBITS section: nothing to compare
                continue
            funcs[sym] = data[hdrs[st_shndx][4] + st_value:hdrs[st_shndx][4] + st_value + st_size]
    return funcs


def compare_functions(bo, ro):
    """Function-by-function comparison.  Returns (verdict, detail).
    verdicts: IDENTICAL | DIFF_FUNC | MISSING_FUNC."""
    fa, fr = elf_functions(bo), elf_functions(ro)
    only_a, only_b = sorted(set(fa) - set(fr)), sorted(set(fr) - set(fa))
    if only_a or only_b:
        return "MISSING_FUNC", "functions only in buddy=%s only in ruyi=%s" % (only_a, only_b)
    diffs = []
    for sym in sorted(fa):
        if fa[sym] != fr[sym]:
            ua, ub = riscv_units(fa[sym]), riscv_units(fr[sym])
            n = sum(1 for k in range(min(len(ua), len(ub))) if ua[k][1] != ub[k][1])
            diffs.append("%s:%d vs %d bytes, %d units differ" % (sym, len(fa[sym]), len(fr[sym]), n))
    if diffs:
        return "DIFF_FUNC", "; ".join(diffs)
    return "IDENTICAL", "%d functions byte-identical: %s" % (len(fa), ", ".join("%s(%d)" % (k, len(fa[k])) for k in sorted(fa)))


def _flip_word(ba, idx):
    bb = bytearray(ba)
    for k in range(4):
        bb[idx * 4 + k] ^= 0xFF
    return bytes(bb)


def _patch_code(path, out, mutate):
    """Copy an ELF64 object and apply `mutate(bytes) -> bytes` (same length) to
    its first code section."""
    data = bytearray(open(path, "rb").read())
    for name, sh_type, sh_flags, off, size in _elf64_sections(data, path):
        if sh_type == 8 or size == 0 or not (sh_flags & 0x4):
            continue
        data[off:off + size] = mutate(bytes(data[off:off + size]))
        break
    open(out, "wb").write(data)


def self_test(real_obj=None, tmpdir=None):
    """Returns {name: bool}.  Synthetic checks + a mutation check on a copy of
    a real Buddy object (when `real_obj` is given)."""
    # real words from buddy.o of mcolscatadd.ew.data_f32.idx_i32 (stored little-endian):
    #   lui a4,0x20300 ; addi a4,a4,0x120 ; msettyp m0,a4 ; mls.rm m0,a0 ; c.ret
    insns = ["20300737", "12070713", "a237002b", "a385002b"]
    code = b"".join(bytes.fromhex(w)[::-1] for w in insns) + bytes.fromhex("8280")
    base = {".text": code}
    res = {}
    res["identical_inputs"] = compare_sections(base, {".text": base[".text"]})[0] == "IDENTICAL"
    res["single_flipped_word"] = compare_sections(base, {".text": _flip_word(base[".text"], 1)})[0] == "DIFF_WORDS"
    res["length_change"] = compare_sections(base, {".text": base[".text"] + b"\x01\x00"})[0] == "DIFF_SIZE"
    res["missing_section"] = compare_sections(base, {})[0] == "ONLY_BUDDY"
    res["extra_section"] = compare_sections({}, base)[0] == "ONLY_RUYI"
    res["compressed_vs_wide_ret"] = compare_sections(         # c.ret (8082) vs ret (00008067): 2 bytes shorter
        {".text": code}, {".text": code[:-2] + bytes.fromhex("67800000")})[0] == "DIFF_SIZE"
    res["compressed_vs_wide_same_size"] = compare_sections(    # same length, different 16-bit unit
        {".text": b"\x82\x80\x01\x00"}, {".text": b"\x82\x80\x02\x00"})[0] == "DIFF_WORDS"
    res["unit_split_16_32"] = riscv_units(
        bytes.fromhex("8280") + bytes.fromhex("20300737")[::-1] + bytes.fromhex("8280")) == \
        [(0, bytes.fromhex("8280")), (2, bytes.fromhex("20300737")[::-1]), (6, bytes.fromhex("8280"))]
    res["unit_split_of_real_code"] = [u[1] for u in riscv_units(code)] == \
        [bytes.fromhex(w)[::-1] for w in insns] + [bytes.fromhex("8280")]

    if real_obj and os.path.exists(real_obj) and tmpdir:
        os.makedirs(tmpdir, exist_ok=True)
        try:
            orig = elf_code_sections(real_obj)
            res["real_obj_only_text"] = list(orig.keys()) == [".text"]
            p_flip = os.path.join(tmpdir, "mut_flip_word.o")
            p_same = os.path.join(tmpdir, "mut_unchanged.o")
            _patch_code(real_obj, p_flip, lambda b: _flip_word(b, 1))   # addi word flipped, same length
            _patch_code(real_obj, p_same, lambda b: b)                   # byte-identical copy
            res["real_obj_copy_is_identical"] = compare_sections(orig, elf_code_sections(p_same))[0] == "IDENTICAL"
            res["real_obj_flipped_word_detected"] = compare_sections(orig, elf_code_sections(p_flip))[0] == "DIFF_WORDS"
        finally:
            shutil.rmtree(tmpdir, ignore_errors=True)
    return res


def words_file(obj, out):
    """Readable evidence via the old-Ruyi objdump (accepts both objects)."""
    if not os.path.exists(OLD_OBJDUMP):
        return "objdump-missing"
    with open(out, "w") as fo, open(out + ".err", "w") as fe:
        rc = subprocess.call([OLD_OBJDUMP, "-d", "--mattr=" + OD_MATTR, obj], stdout=fo, stderr=fe)
    if rc != 0:
        os.remove(out)
        return "objdump-rc=%d" % rc
    os.remove(out + ".err")
    return "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", default=os.path.join(ROOT, "results/phase1_dtype_probe/run"))
    ap.add_argument("--out", default=None, help="output stem (default: <run>/backend_compare)")
    args = ap.parse_args()
    rows = list(csv.DictReader(open(os.path.join(args.run, "stages.tsv")), delimiter="\t"))
    first = os.path.join(args.run, rows[0]["probe"], "buddy.o") if rows else None
    st = self_test(first, os.path.join(args.run, "_selftest_tmp"))
    out, words_status = [], Counter()
    for r in rows:
        d = os.path.join(args.run, r["probe"])
        bo, ro = os.path.join(d, "buddy.o"), os.path.join(d, "ruyi.o")
        if not (os.path.exists(bo) and os.path.exists(ro)):
            out.append([r["probe"], "MISSING_OBJECT", "buddy.o=%s ruyi.o=%s" % (os.path.exists(bo), os.path.exists(ro))])
            continue
        verdict, detail = compare_sections(elf_code_sections(bo), elf_code_sections(ro))
        fverdict, fdetail = compare_functions(bo, ro)          # D-039: instruction bytes per function, padding excluded
        words_status[words_file(bo, os.path.join(d, "buddy.words"))] += 1
        words_status[words_file(ro, os.path.join(d, "ruyi.words"))] += 1
        out.append([r["probe"], verdict, detail, fverdict, fdetail,
                    {"buddy_o_sha256": sha256_file(bo), "ruyi_o_sha256": sha256_file(ro),
                     "ll_sha256": sha256_file(os.path.join(d, "buddy.ll"))}])
    stem = args.out or os.path.join(args.run, "backend_compare")
    vc = Counter(e[1] for e in out)
    fc = Counter(e[3] for e in out if len(e) > 4)
    block = {
        "method": "raw bytes of every SHF_EXECINSTR section of buddy.o vs ruyi.o (ELF64 parsed in Python; "
                  ".eh_frame/CFI and non-alloc metadata excluded); unit split: low 2 bits == 11 => 32-bit, else 16-bit",
        "method_functions": "per STT_FUNC symbol (st_size bytes, i.e. WITHOUT inter-function alignment padding): "
                            "Buddy-llc aligns functions to 4 bytes (2-byte nop), Ruyi to 2 bytes -> section-level DIFF_SIZE "
                            "can be alignment only (D-039)",
        "probes": len(out), "verdicts": dict(vc), "function_verdicts": dict(fc),
        "buddy_objdump": "old-Ruyi %s -d --mattr=%s (only disassembler accepting both objects; evidence only)"
                         % (OLD_OBJDUMP, OD_MATTR),
        "old_objdump_sha256": sha256_file(OLD_OBJDUMP) if os.path.exists(OLD_OBJDUMP) else "MISSING",
        "words_files_status": dict(words_status),
        "self_test": st, "self_test_all_pass": all(st.values()),
        "self_test_real_obj": first, "entries": out,
    }
    json.dump(block, open(stem + ".json", "w"), indent=1)
    with open(stem + ".txt", "w") as f:
        f.write("probe\tverdict\tdetail\tfunc_verdict\tfunc_detail\n")
        for e in out:
            if len(e) > 4:
                f.write("%s\t%s\t%s\t%s\t%s\n" % (e[0], e[1], e[2], e[3], e[4]))
            else:
                f.write("%s\t%s\t%s\n" % (e[0], e[1], e[2]))
    print("self-test:", "ALL PASS (%d checks)" % len(st) if block["self_test_all_pass"] else st)
    print("compared %d probes -> %s.json  section verdicts: %s  function verdicts: %s  words: %s" % (len(out), stem, dict(vc), dict(fc), dict(words_status)))
    return 0 if block["self_test_all_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
