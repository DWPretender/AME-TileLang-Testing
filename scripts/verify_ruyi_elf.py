#!/usr/bin/env python3
"""Prove that every object linked into a Ruyi ELF is traceable to the toolchain its configuration claims.

Runs after scripts/run_ruyi_gem5_acceptance.py.  Admission criterion 8 for CONFIG_B is "every object
traces to the new Ruyi toolchain".  Traceability is a CHAIN OF CUSTODY over what the driver itself
recorded with -save-temps -v, verified link by link:

  T1 driver_identity      the binary that compiled + linked is the configuration's driver (sha256), and
                          the linker it invoked (--ld-path) is the configuration's ld.lld (sha256)
  T2 source_identity      every glue source / header / check.c hash recorded by the runner equals the
                          file on disk now (the inputs are the frozen runtime + the frozen case)
  T3 object_custody       the runner kept every object the driver compiled (crt0.o runtime.o main.o
                          trap.o check.o) and ruyi.o; each kept object's sha256 equals the recorded one
  T4 linker_inputs_exact  the ld.lld invocation printed by the driver consumes EXACTLY those objects
                          and nothing else (no Buddy object, no old-toolchain object, no hidden runtime)
  T5 code_reproducible    recompiling each glue source with the configuration's driver yields an object
                          whose ALLOCATED sections (.text.* .rodata.* .data.*) are byte-identical to the
                          kept object.  (Whole-file identity is NOT required: symbol tables and DWARF
                          carry output names / paths / -save-temps intermediate names.)
  T6 probe_from_shared_ir ruyi.o rebuilt by the new Ruyi clang from the frozen .ll is byte-identical
  T7 elf_arch_pure_xame   the ELF's Tag_RISCV_arch equals the new Ruyi's string for ruyi.o; no boscztt
  T8 dut                  target instruction is in the ELF disassembly, executed exactly once, PC equal
  T9 not_buddy_elf        the ELF differs from the Buddy ELF of the same case

Every check names what failed; an empty match set is a failure.  Writes <case>/provenance.json.
For CONFIG_A, T7 is reported False by construction (A is a hybrid by definition) and is not a defect.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ruyi_acceptance_config as C

ROOT = C.ROOT
GLUE_KEEP = ("crt0.o", "runtime.o", "main.o", "trap.o", "check.o")


def sha(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def arch_attr(path):
    """Tag_RISCV_arch string of an ELF (ASCII, e.g. rv64i2p1_..._xame0p6)."""
    m = re.search(rb"rv64[A-Za-z0-9_]+", Path(path).read_bytes())
    return m.group(0).decode() if m else ""


def allocated_sections(path):
    """name -> sha256(content) for every SHF_ALLOC, non-NOBITS section."""
    b = Path(path).read_bytes()
    shoff = struct.unpack_from("<Q", b, 0x28)[0]
    entsize, n, strndx = struct.unpack_from("<HHH", b, 0x3a)
    sh = [struct.unpack_from("<IIQQQQIIQQ", b, shoff + i * entsize) for i in range(n)]
    stro = sh[strndx][4]
    out = {}
    for s in sh:
        name = b[stro + s[0]: b.index(b"\0", stro + s[0])].decode()
        typ, flags, off, size = s[1], s[2], s[4], s[5]
        if typ == 8 or size == 0 or not (flags & 0x2):
            continue
        out[name] = hashlib.sha256(b[off: off + size]).hexdigest()
    return out


def parse_linker_line(stderr):
    """The ld.lld invocation echoed by `clang -v`: (ld_path, [input object names]).

    The glue objects appear as bare names ("crt0.o runtime.o ..."), the probe object as an unquoted
    absolute path.  Every whitespace-separated token ending in .o that is not an -o<value> option is
    an input object; its basename is returned so the comparison is directory-independent.
    """
    m = re.search(r'^\s*"([^"]*/ld\.lld)"(.*)$', stderr or "", re.M)
    if not m:
        return None, None
    inputs = []
    for tok in m.group(2).split():
        if tok.endswith(".o") and not tok.startswith("-"):
            inputs.append(Path(tok).name)
    return m.group(1), inputs


def verify_case(d, case_dir, config, llvm_ir):
    d, case_dir = Path(d), Path(case_dir)
    cfg = C.CONFIGS[config]
    result = json.loads((d / "result.json").read_text())
    checks, detail = {}, {}
    elf, obj = d / "probe_ruyi.elf", d / "ruyi.o"
    prov = result.get("link_provenance") or {}
    link_stderr = (d / "stage.link.stderr").read_text()

    # ---- T1 driver identity
    ld_path, ld_inputs = parse_linker_line(link_stderr)
    detail["ld_lld"] = ld_path
    detail["ld_lld_inputs"] = ld_inputs
    checks["T1_driver_identity"] = (
        prov.get("driver") == str(cfg["driver"]) and Path(prov.get("driver", "/")).is_file()
        and sha(cfg["driver"]) == prov.get("driver_sha256")
        and ld_path is not None and Path(ld_path).resolve() == cfg["ld_path"].resolve()
        and sha(cfg["ld_path"]) == prov.get("ld_sha256"))
    # ---- T2 source identity (recorded == on disk now)
    sources = prov.get("glue_sources") or {}
    checks["T2_source_identity"] = bool(sources) and all(Path(p).is_file() and sha(p) == h for p, h in sources.items())
    detail["glue_sources_recorded"] = len(sources)
    # ---- T3 object custody
    kept = {}
    ok = True
    for name in (*GLUE_KEEP, "ruyi.o"):
        rec = (prov.get("objects") or {}).get(name)
        path = (d / "objects" / name) if name != "ruyi.o" else obj
        good = bool(rec) and path.is_file() and sha(path) == rec.get("sha256")
        kept[name] = {"sha256": sha(path) if path.is_file() else None, "recorded": (rec or {}).get("sha256"), "ok": good}
        ok = ok and good
    checks["T3_object_custody"] = ok
    detail["objects"] = kept
    # ---- T4 linker consumed exactly those objects
    checks["T4_linker_inputs_exact"] = (ld_inputs is not None and sorted(Path(x).name for x in ld_inputs) == sorted((*GLUE_KEEP, "ruyi.o")))
    # ---- T5 code reproducible (allocated sections) per glue object
    tmp = d / "provenance_rebuild"
    tmp.mkdir(exist_ok=True)
    include = [part for h in (*C.GLUE_HEADERS, case_dir) for part in ("-I", h)]
    src_by_name = dict(zip(GLUE_KEEP, [Path(s) for s in C.source_paths(case_dir)]))
    repro, repro_ok = {}, True
    for name in GLUE_KEEP:
        out = tmp / name
        argv = [str(cfg["driver"]), *cfg["driver_target"], *C.GLUE_CFLAGS, *include, "-c", str(src_by_name[name]), "-o", str(out)]
        p = subprocess.run(argv, cwd=d, capture_output=True, text=True, timeout=300)
        item = {"source": str(src_by_name[name]), "driver_returncode": p.returncode}
        if p.returncode == 0:
            a, b = allocated_sections(d / "objects" / name), allocated_sections(out)
            same = [k for k in a if a[k] == b.get(k)]
            diff = sorted(set(a) ^ set(b)) or [k for k in a if a[k] != b.get(k)]
            item.update(sections_kept=len(a), sections_rebuilt=len(b), identical_sections=len(same), differing_sections=diff)
            if not a or diff:
                repro_ok = False
        else:
            item["stderr"] = p.stderr.strip()[:300]
            repro_ok = False
        repro[name] = item
        out.unlink(missing_ok=True)
    checks["T5_code_reproducible"] = repro_ok
    detail["glue_rebuild"] = repro
    # ---- T6 probe from the shared IR
    fresh_s, fresh_o = tmp / "rebuilt_ruyi.s", tmp / "rebuilt_ruyi.o"
    subprocess.run([str(cfg["probe_clang"]), *C.XAME, *C.IR_FLAGS, str(llvm_ir), "-o", str(fresh_s)], cwd=d, capture_output=True, text=True, timeout=300, check=True)
    subprocess.run([str(cfg["probe_clang"]), *C.XAME, *C.ASM_FLAGS, str(fresh_s), "-o", str(fresh_o)], cwd=d, capture_output=True, text=True, timeout=300, check=True)
    checks["T6_probe_from_shared_ir"] = (obj.is_file() and sha(obj) == sha(fresh_o) and sha(llvm_ir) == result.get("llvm_ir_sha256")
                                          and result.get("llvm_ir_sha256") is not None)
    detail["probe"] = {"object_sha256": sha(obj), "rebuilt_sha256": sha(fresh_o), "llvm_ir_sha256": sha(llvm_ir)}
    # ---- T7 ELF arch attribute
    elf_arch, obj_arch = arch_attr(elf), arch_attr(obj)
    detail["elf_arch_attr"], detail["probe_object_arch_attr"] = elf_arch, obj_arch
    if config == "B":
        checks["T7_elf_arch_pure_xame"] = (elf_arch == obj_arch and "xame" in elf_arch and "boscztt" not in elf_arch)
    else:
        checks["T7_elf_arch_pure_xame"] = False   # CONFIG_A is a hybrid by definition; recorded, not a defect
        detail["T7_note"] = "LEGACY_VERIFIED_HYBRID: boscztt/vector attribute text from old bare-metal glue (expected)"
    # ---- T8 DUT
    objdump = C.NEW_BIN / "llvm-objdump" if config == "B" else C.OLD_BIN / "llvm-objdump"
    mattr = "+xame,+xame-gem5" if config == "B" else "+boscztt,+boscztt-ame-gem5"
    dis = subprocess.run([str(objdump), "-d", f"--mattr={mattr}", str(elf)], capture_output=True, text=True, timeout=180).stdout
    static = sorted({"0x" + x for x in re.findall(r"^\s*([0-9a-f]+):\s+[0-9a-f]+\s+" + re.escape(result["instruction"]) + r"\s", dis, re.M)})
    checks["T8a_dut_in_static_disasm"] = bool(static)
    checks["T8b_dut_executed_once"] = result.get("trace_dut_hits") == 1
    checks["T8c_dut_pc_matches_static"] = (result.get("trace_pc_matches_static") is True and result.get("trace_dut_pcs") == static)
    detail["dut_static_pcs"], detail["dut_trace_pcs"] = static, result.get("trace_dut_pcs")
    # ---- T9 not the Buddy ELF
    buddy = next((p for p in (C.FROZEN_SUITE / g / result["case_id"] / "probe.elf" for g in ("phase2", "phase4")) if p.is_file()), None)
    checks["T9_not_buddy_elf"] = buddy is not None and sha(elf) != sha(buddy)
    detail["elf_sha256"], detail["buddy_elf_sha256_same_case"] = sha(elf), (sha(buddy) if buddy else None)

    out = {"case_id": result["case_id"], "config": config, "config_name": cfg["name"], "checks": checks,
           "all_pass": all(checks.values()),
           "admission_B_satisfied": all(checks.values()) if config == "B" else None,
           "failed_checks": [k for k, v in checks.items() if not v], "detail": detail}
    (d / "provenance.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    shutil.rmtree(tmp, ignore_errors=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--run", required=True, type=Path)
    ap.add_argument("--config", required=True, choices=("A", "B"))
    ap.add_argument("--group", required=True, choices=("phase2", "phase4"))
    args = ap.parse_args()
    run = args.run.resolve(strict=True)
    cases = ROOT / ("tests/phase2" if args.group == "phase2" else "tests/dtype/stress_v1")
    idx = {e["case_id"]: e for e in json.loads((cases / "case_index.json").read_text())}
    rows, failed = [], []
    for line in (run / "cases.jsonl").read_text().splitlines():
        r = json.loads(line)
        d = run / r["case_id"]
        if not (d / "probe_ruyi.elf").is_file():
            rows.append({"case_id": r["case_id"], "config": args.config, "all_pass": False, "failed_checks": ["no_elf"],
                         "reason": f"{r.get('failure_stage')} failed; no ELF to verify"})
            failed.append(r["case_id"])
            continue
        out = verify_case(d, cases / "cases" / idx[r["case_id"]]["rel_dir"], args.config, C.FROZEN_SUITE / args.group / r["case_id"] / "buddy.ll")
        rows.append(out)
        if not out["all_pass"]:
            failed.append(r["case_id"])
    keys = sorted({k for r in rows for k in (r.get("checks") or {})})
    summary = {"config": args.config, "config_name": C.CONFIGS[args.config]["name"], "group": args.group, "n": len(rows),
               "all_pass": sum(bool(r["all_pass"]) for r in rows), "failed": failed,
               "per_check_pass": {k: sum(bool((r.get("checks") or {}).get(k)) for r in rows) for k in keys}}
    (run / "provenance_summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    print(json.dumps(summary, indent=1))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
