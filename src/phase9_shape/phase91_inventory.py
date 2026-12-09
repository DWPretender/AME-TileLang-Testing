#!/usr/bin/env python3
"""Phase 9.1 — read-only shape / profile capability inventory.

Collects, for each toolchain, the real version, binary sha256, git commit
(where obtainable) and the matrix shapes / XAME profiles it supports, from
three INDEPENDENT evidence sources:

  1. source trees      (new Ruyi: RISCVXAME.h, Type.cpp, RISCVISelDAGToDAG.cpp;
                        gem5: isa.cc, misc.hh, ztt_conf.isa, types.hh, RISCVISA.py,
                        ame_config.py)  -- line-numbered excerpts
  2. binary strings    (Buddy binaries ship no source; their LLVM layer embeds the
                        same diagnostic texts as the Ruyi source)
  3. live probes       (sub-process runs that only read: --version / --build-info;
                        and ONE write-free LLVM IR parse probe per candidate shape
                        through ruyi llvm-mc, which exercises Type.cpp checkParams)

Nothing is installed, rebuilt or modified.  Scratch files go to --scratch
(default /tmp/opencode/phase91_<utc>).  Outputs go to --out (records/phase9_shape).

The inventory deliberately does NOT infer gem5 support from compile success
(task sheet section 3): gem5 support is derived from the simulator source and
the hard-coded AMENLEN only.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shape_common as C  # noqa: E402


def run(cmd, timeout=120, cwd=None, stdin=None):
    """Run a command; return (rc, stdout, stderr).  Never raises on non-zero rc."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=cwd, input=stdin)
        return p.returncode, p.stdout or "", p.stderr or ""
    except subprocess.TimeoutExpired:
        return 124, "", "TIMEOUT after %ss\n" % timeout
    except (FileNotFoundError, OSError) as e:
        return 127, "", "NOT FOUND / cannot exec: %s\n" % e


def sha256(path):
    return C.sha256_file(path)


def version_line(binpath):
    rc, out, err = run([binpath, "--version"])
    lines = [l.strip() for l in (out + err).splitlines() if l.strip()]
    return dict(rc=rc, lines=lines[:3])


def grep_lines(path, pattern, context=0):
    """Line-numbered matches (regex) in a text file."""
    out = []
    if not os.path.isfile(path):
        return None
    rx = re.compile(pattern)
    with open(path, errors="replace") as f:
        L = f.readlines()
    for i, line in enumerate(L):
        if rx.search(line):
            lo, hi = max(0, i - context), min(len(L), i + context + 1)
            for k in range(lo, hi):
                out.append("%d: %s" % (k + 1, L[k].rstrip()))
            if context:
                out.append("--")
    return out


def binary_strings(binpath, patterns):
    """Return, for each regex, the distinct matching printable strings in the binary.

    LLVM merges string literals into one pool, so a diagnostic is usually a SUBSTRING of
    a much longer run of printable bytes (e.g. "...register groupZTT requires a 4 by
    4 or 8 by 8 element squareZTT square count...").  We therefore search each regex
    inside every printable run and report the matched text itself (bounded to 160
    chars), not the whole run.  All patterns are combined into ONE alternation so
    each run is scanned once (the binaries are >100 MB)."""
    res = {p: [] for p in patterns}
    names = list(patterns)
    combined = re.compile("|".join("(?P<p%d>%s)" % (i, patterns[n]) for i, n in enumerate(names)))
    with open(binpath, "rb") as f:
        data = f.read()
    for run_ in re.finditer(rb"[\x20-\x7e]{6,}", data):
        t = run_.group().decode("ascii")
        for m in combined.finditer(t):
            key = names[int(m.lastgroup[1:])]
            s = t[max(0, m.start() - 20): m.end() + 20]
            if s not in res[key]:
                res[key].append(s[:160])
    return res


def probe_llvm_ir_parse(n, scratch, tag):
    """Write-free-shape probe: does the LLVM IR parser (Type.cpp checkParams) accept
    target("riscv.ztt.matrix", i32, N, N)?  Uses a minimal .ll whose only content is a
    declare of an external function taking that type by value (the historical R7-003/004
    reproductions show this exact form round-trips through buddy-translate)."""
    d = os.path.join(scratch, "parse_%s_n%d" % (tag, n))
    os.makedirs(d, exist_ok=True)
    ll = os.path.join(d, "t.ll")
    with open(ll, "w") as f:
        f.write('declare void @sink(target("riscv.ztt.matrix", i32, %d, %d))\n' % (n, n))
    rc, out, err = run([C.TOOLS["ruyi-clang"], "-x", "ir", "-S", "-o", os.path.join(d, "out.ll"), ll,
                        "--target=riscv64-unknown-elf", "-march=rv64gc_xame", "-mabi=lp64d"])
    with open(os.path.join(d, "stderr.txt"), "w") as f:
        f.write(err)
    return dict(N=n, rc=rc, accepted=(rc == 0), first_diag=(err.strip().splitlines()[0] if err.strip() else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=C.RECORDS)
    ap.add_argument("--scratch", default="/tmp/opencode/phase91_" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    os.makedirs(a.scratch, exist_ok=True)
    inv = dict(schema="ame-phase9/inventory/v1", captured_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
               mode="read-only (version / sha256 / source grep / binary strings / write-free parse probe)",
               scratch_dir=a.scratch, tools={}, toolchains={}, sources={}, probes={}, shapes={})

    # ---- 1. tool identity ---------------------------------------------------------------
    for name, path in C.TOOLS.items():
        ent = dict(path=path, exists=os.path.exists(path))
        if ent["exists"]:
            ent["sha256"] = sha256(path)
            if name.endswith("opt") or "clang" in name or "llc" in name or "translate" in name or "lld" in name or "objdump" in name or "llvm-mc" in name:
                v = version_line(path)
                ent["version_rc"] = v["rc"]
                ent["version"] = v["lines"]
        inv["tools"][name] = ent
    # gem5 build info
    rc, out, err = run([C.GEM5, "--build-info"])
    inv["tools"]["gem5.opt"]["build_info_rc"] = rc
    inv["tools"]["gem5.opt"]["build_info"] = [l for l in (out + err).splitlines() if l.strip()][:3]
    # git commits where obtainable
    git = {}
    for label, d in (("new_ruyi_src", C.NEW_RUYI_SRC), ("ame_gem5", C.AME_GEM5), ("buddy_src_unrelated", "/home/dw/AME_Dialect_env/buddy/source")):
        rc, out, err = run(["git", "-C", d, "rev-parse", "HEAD"])
        git[label] = dict(dir=d, is_git=(rc == 0), head=(out.strip() if rc == 0 else None))
    rc, out, err = run(["git", "-C", "/home/dw/AME_Dialect_env/buddy/source", "describe", "--tags", "--always"])
    git["buddy_src_unrelated"]["describe"] = out.strip() if rc == 0 else None
    inv["git"] = git

    inv["toolchains"] = dict(
        buddy_mlir=dict(bin_dir=C.BUDDY_BIN, version="v0.1.9 release tarball (binaries report only 'LLVM version 24.0.0git')",
                        source_available=False,
                        commit="NOT verifiable locally (release tarball, no .git); release tag per records/environment_snapshot.json = 100cd561b3fd817044f33aa7d235dd7413d49f03",
                        note="/home/dw/AME_Dialect_env/buddy/source is a DIFFERENT tree (no Ztt dialect); not used as evidence"),
        new_ruyi=dict(bin_dir=C.NEW_RUYI_BIN, source_tree=C.NEW_RUYI_SRC,
                      commit="542365c9 (tarball ruyi-xame-542365c9.tar.gz; not git-verifiable locally)", has_source=True),
        old_ruyi=dict(bin_dir=C.OLD_RUYI + "/bin", source_available=False,
                      commit="d51ccae5a8430cf11c91f5c1a562307e8fd3faf1 (embedded in clang --version)"),
        ame_gem5=dict(binary=C.GEM5, config=C.GEM5_CONFIG, source_tree=C.AME_GEM5, has_source=True,
                      commit="NOT verifiable locally (not a git repo); claimed 6677b2c8 per environment_snapshot.json"),
    )

    # ---- 2. source evidence (line-numbered) --------------------------------------------
    S = inv["sources"]
    ruyi = C.NEW_RUYI_SRC
    S["ruyi_RISCVXAME.h"] = dict(path=ruyi + "/llvm/include/llvm/Support/RISCVXAME.h",
                                 lines=grep_lines(ruyi + "/llvm/include/llvm/Support/RISCVXAME.h", r"XAMEDefaultProfile|XAMEGem5Profile|TileSide|UnitBits|getXAMEProfile"))
    S["ruyi_Type.cpp_checkParams"] = dict(path=ruyi + "/llvm/lib/IR/Type.cpp",
                                          lines=grep_lines(ruyi + "/llvm/lib/IR/Type.cpp", r'riscv\.ztt\.matrix|Side != 4|4 by 4 or 8 by 8|profile limit|getIntParameter\(1\) != Side'))
    S["ruyi_RISCVISelDAGToDAG.cpp"] = dict(path=ruyi + "/llvm/lib/Target/RISCV/RISCVISelDAGToDAG.cpp",
                                            lines=grep_lines(ruyi + "/llvm/lib/Target/RISCV/RISCVISelDAGToDAG.cpp", r"getXAMEProfile|hasXAMEGem5|Profile\.TileSide|shape does not match|element width exceeds|require xame"))
    S["ruyi_RISCVFeatures.td"] = dict(path=ruyi + "/llvm/lib/Target/RISCV/RISCVFeatures.td",
                                      lines=grep_lines(ruyi + "/llvm/lib/Target/RISCV/RISCVFeatures.td", r"xame|XAME|Ztt|ZTT"))
    g = C.AME_GEM5
    S["gem5_isa.cc"] = dict(path=g + "/src/arch/riscv/isa.cc",
                            lines=grep_lines(g + "/src/arch/riscv/isa.cc", r"MISCREG_AMENLEN|MISCREG_AMEUDSZ"))
    S["gem5_misc.hh"] = dict(path=g + "/src/arch/riscv/regs/misc.hh",
                             lines=grep_lines(g + "/src/arch/riscv/regs/misc.hh", r"CSR_AMENLEN|CSR_AMEUDSZ|\"amenlen\"|\"ameudsz\""))
    S["gem5_ztt_conf.isa_zttTileLen"] = dict(path=g + "/src/arch/riscv/isa/formats/ztt_conf.isa",
                                             lines=grep_lines(g + "/src/arch/riscv/isa/formats/ztt_conf.isa", r"zttTileLen|MISCREG_AMENLEN|MISCREG_AMEUDSZ|tileBits"))
    S["gem5_types.hh"] = dict(path=g + "/src/arch/riscv/types.hh",
                              lines=grep_lines(g + "/src/arch/riscv/types.hh", r"MaxMatLenInBits|MaxMatRowLenInBits"))
    S["gem5_RiscvISA.py_params"] = dict(path=g + "/src/arch/riscv/RiscvISA.py",
                                        lines=grep_lines(g + "/src/arch/riscv/RiscvISA.py", r"ame_backend_state|ame_max_int_dtype|ame_nlen|amenlen|matrix_len"))
    S["gem5_ame_config.py_args"] = dict(path=C.GEM5_CONFIG,
                                        lines=grep_lines(C.GEM5_CONFIG, r"add_argument|matrix|nelem|amenlen|len"))
    S["gem5_ztt_mv.isa"] = dict(path=g + "/src/arch/riscv/isa/formats/ztt_mv.isa",
                                lines=grep_lines(g + "/src/arch/riscv/isa/formats/ztt_mv.isa", r"MISCREG_AMENLEN"))
    # do the R7 arithmetic formats read AMENLEN?  (they go through zttTileLen -> AMENLEN)
    for f in ("ztt_arith.isa", "ztt_mem.isa"):
        S["gem5_" + f + "_len_refs"] = dict(path=g + "/src/arch/riscv/isa/formats/" + f,
                                             lines=grep_lines(g + "/src/arch/riscv/isa/formats/" + f, r"zttTileLen\(|MISCREG_AMENLEN"))
    # gem5 python: any other config exposing an AME length?
    hits = []
    for root, _, files in os.walk(g + "/src/python"):
        for fn in files:
            if fn.endswith(".py"):
                p = os.path.join(root, fn)
                with open(p, errors="replace") as fh:
                    for i, line in enumerate(fh):
                        if re.search(r"amenlen|ame_nlen|ame_len|AME_NELEM|matrix_len", line, re.I):
                            hits.append("%s:%d: %s" % (p.replace(g, ""), i + 1, line.rstrip()))
    S["gem5_python_ame_length_params"] = dict(search_root=g + "/src/python", hits=hits, conclusion="NO python parameter sets AMENLEN" if not hits else "SEE HITS")
    # main.c hard-coded len==4 (historical, read-only)
    S["historical_isa_main.c"] = dict(path=C.ISA_DIR + "/main.c",
                                      lines=grep_lines(C.ISA_DIR + "/main.c", r"0xcc0|0xcc1|len != 4|UNRESOLVED|N=%lu"))

    # ---- 3. binary string evidence ------------------------------------------------------
    B = inv.setdefault("binary_strings", {})
    # Buddy's string pool splits the square rule into two adjacent literals
    # ("ZTT requires a 4 by " + "4 or 8 by 8 element square"); match the fragments.
    pats = {
        "square_rule_frag1": r"ZTT requires a 4 by",
        # the binary's own text (string pool) carries a doubled "8": "4 or 8 by 8 8 element square"
        "square_rule_frag2": r"4 or 8 by 8 8 element square",
        "shape_profile_mismatch": r"ZTT matrix shape does not match the selected xame profile",
        "profile_limit": r"ZTT element width (?:must be a power of two up to|exceeds) the (?:selected xame )?profile (?:limit|)",
        "requires_xame": r"ZTT matrix (?:values|arguments) require xame",
        "feature_xame_gem5": r"xame-gem5",
        "square_count_frag1": r"ZTT square count must form",
        "square_count_frag2": r"a complete packed reg[a-z]+ register group",
    }
    for tool in ("buddy-opt", "buddy-translate", "buddy-llc"):
        B[tool] = {k: v[:3] for k, v in binary_strings(C.TOOLS[tool], pats).items()}
    # old Ruyi: the same rules under the older 'boscztt' spelling
    pats_old = {
        "profile_change": r"a function using boscztt types cannot change the translation unit's matrix profile",
        "profile_type": r"boscztt type %0 is not available in the %1 profile",
    }
    B["old-ruyi-clang"] = {k: v[:3] for k, v in binary_strings(C.TOOLS["old-ruyi-clang"], pats_old).items()}
    # what -mboscztt-profile values does the old Ruyi accept?  (read-only: bad value -> diagnostic)
    rc, out, err = run([C.TOOLS["old-ruyi-clang"], "--target=riscv64-unknown-elf", "-march=rv64gcv_boscztt", "-mboscztt-profile=not-a-profile", "-x", "c", "-c", "-o", "/dev/null", "/dev/null"])
    B["old-ruyi-clang"]["profile_flag_choices_diag"] = (err.strip().splitlines()[:4] if err.strip() else ["(no diagnostic) rc=%d" % rc])
    # the old Ruyi embeds its profile name as a plain token next to the option; look for it
    B["old-ruyi-clang"]["ame_gem5_token_context"] = binary_strings(C.TOOLS["old-ruyi-clang"], {"p": r"ame-gem5"})["p"][:3]

    # ---- 4. live write-free probes ------------------------------------------------------
    P = inv["probes"]
    P["llvm_ir_parse_ruyi"] = [probe_llvm_ir_parse(n, a.scratch, "ruyi") for n in C.CANDIDATES]
    # Buddy-llc / buddy-opt --version + a check that buddy-opt knows the ame dialect ops (static string presence)
    P["buddy_opt_has_lower_ame_pass"] = None
    rc, out, err = run([C.TOOLS["buddy-opt"], "--help-hidden"])
    P["buddy_opt_has_lower_ame_pass"] = dict(rc=rc, has_lower_ame=("--lower-ame" in out), has_verify_ame=("--verify-ame" in out))

    # ---- 5. per-shape derivation --------------------------------------------------------
    for n in C.CANDIDATES:
        f = C.shape_facts(n)
        f["MLIR_TYPE"] = C.mlir_type(n)
        f["llvm_layer_accepted"] = n in C.LLVM_ACCEPTED_SIDES
        f["matching_ruyi_profile"] = next((k for k, p in C.XAME_PROFILES.items() if p["tile_side"] == n), None)
        f["matching_buddy_profile"] = f["matching_ruyi_profile"]  # same LLVM layer
        f["gem5_amenlen"] = C.GEM5_AMENLEN
        f["gem5_profile_match"] = (n == C.GEM5_AMENLEN)
        f["gem5_tile_bits_fit_zttTileLen_i32"] = f["tile_bits_fit_gem5_zttTileLen"]
        inv["shapes"][str(n)] = f
    with open(os.path.join(a.out, "shape_inventory.json"), "w") as f:
        json.dump(inv, f, indent=1)
    print(json.dumps({k: inv[k] for k in ("probes", "shapes")}, indent=1))
    print("wrote", os.path.join(a.out, "shape_inventory.json"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
