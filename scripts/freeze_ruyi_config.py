#!/usr/bin/env python3
"""Freeze the toolchain / configuration hashes for a Ruyi acceptance run and compare CONFIG_A vs CONFIG_B.

  freeze  : hash every binary, source, header, linker script, simulator and config file the full run
            will use; refuse if any differs from records/environment_snapshot.sha256 (the pinned env).
  compare : per case, for the three migration cases: shared IR hash, ELF hashes, DUT disassembly,
            ownership, trace PC, Oracle expected/actual, input integrity — side by side.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ruyi_acceptance_config as C

ROOT = C.ROOT


def sha(p):
    with open(p, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def version(p):
    """First non-empty line of `<tool> --version` (the line that names the version), plus the full text."""
    r = subprocess.run([str(p), "--version"], capture_output=True, text=True, timeout=60)
    lines = [l.strip() for l in (r.stdout + r.stderr).splitlines() if l.strip()]
    return lines[0] if lines else "UNKNOWN"


def full_version(p):
    r = subprocess.run([str(p), "--version"], capture_output=True, text=True, timeout=60)
    return (r.stdout + r.stderr).strip()


def freeze(out):
    files = {}
    for label, path in (("clang_new", C.NEW_BIN / "clang"), ("ld.lld_new", C.NEW_BIN / "ld.lld"),
                        ("llvm-objdump_new", C.NEW_BIN / "llvm-objdump"), ("llvm-objdump_old", C.OLD_BIN / "llvm-objdump"),
                        ("gem5.opt", C.GEM5), ("ame_config.py", C.GEM5_CONFIG), ("link.ld", C.LINK_LD),
                        *[(f"glue:{s.name}", s) for s in C.GLUE_SOURCES], *[(f"hdr:{h.name}", h) for h in sorted((C.GLUE / "include").glob("*.h"))]):
        files[label] = {"path": str(path), "sha256": sha(path)}
    files["clang_new"]["version"], files["clang_new"]["version_full"] = version(C.NEW_BIN / "clang"), full_version(C.NEW_BIN / "clang")
    files["ld.lld_new"]["version"] = version(C.NEW_BIN / "ld.lld")
    files["gem5.opt"]["version"] = version(C.GEM5)
    # cross-check against the pinned environment snapshot (only entries that exist there)
    pinned = {}
    for line in (ROOT / "records" / "environment_snapshot.sha256").read_text().splitlines():
        if line.strip() and not line.startswith("#"):
            h, _, p = line.partition("  ")
            pinned[p.strip()] = h.strip()
    checked, mismatch = 0, []
    for label, rec in files.items():
        p = rec["path"]
        if p in pinned:
            checked += 1
            if pinned[p] != rec["sha256"]:
                mismatch.append(label)
    doc = {"config": {k: {"name": v["name"], "role": v["role"],
                          "driver": str(v["driver"]), "driver_target": list(v["driver_target"]),
                          "ld_path": str(v["ld_path"]), "probe_clang": str(v["probe_clang"])} for k, v in C.CONFIGS.items()},
           "flags": {"XAME": list(C.XAME), "IR_FLAGS": list(C.IR_FLAGS), "GLUE_CFLAGS": list(C.GLUE_CFLAGS),
                     "LINK_TAIL": list(C.LINK_TAIL), "PROVENANCE_FLAGS": list(C.PROVENANCE_FLAGS), "GEM5_CMD": list(C.GEM5_CMD)},
           "provenance": C.PROVENANCE, "files": files, "pinned_entries_checked": checked, "pinned_mismatch": mismatch}
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({"frozen": str(out), "files": len(files), "pinned_checked": checked, "pinned_mismatch": mismatch}, indent=1))
    return int(bool(mismatch))


def compare(run_a, run_b, group, out):
    cases = ROOT / ("tests/phase2" if group == "phase2" else "tests/dtype/stress_v1")
    idx = {e["case_id"]: e for e in json.loads((cases / "case_index.json").read_text())}
    rows = []
    for line in (run_b / "cases.jsonl").read_text().splitlines():
        b = json.loads(line)
        cid = b["case_id"]
        ra = json.loads((run_a / cid / "result.json").read_text())
        rb = json.loads((run_b / cid / "result.json").read_text())
        pa = json.loads((run_a / cid / "provenance.json").read_text())
        pb = json.loads((run_b / cid / "provenance.json").read_text())
        case = json.loads((cases / "cases" / idx[cid]["rel_dir"] / "case.json").read_text())
        row = {
            "case_id": cid, "legality": case["legality"], "instruction": case["instruction"], "dtype": case["dtype"],
            "expected_behavior": case["expected_behavior"],
            "llvm_ir_sha256": {"A": ra["llvm_ir_sha256"], "B": rb["llvm_ir_sha256"], "equal": ra["llvm_ir_sha256"] == rb["llvm_ir_sha256"]},
            "elf_sha256": {"A": ra["elf_sha256"], "B": rb["elf_sha256"]},
            "elf_identical": ra["elf_sha256"] == rb["elf_sha256"],
            "status": {"A": ra["status"], "B": rb["status"]},
            "oracle": {"A": {"status": ra["oracle"]["status"], "method": ra["oracle"]["comparison_method"], "reason": ra["oracle"]["reason"]},
                       "B": {"status": rb["oracle"]["status"], "method": rb["oracle"]["comparison_method"], "reason": rb["oracle"]["reason"]}},
            "oracle_output_equal": ra["oracle"].get("oracle_output") == rb["oracle"].get("oracle_output"),
            "actual_outs_equal": ra["outs"] == rb["outs"],
            "amestatus": {"A": ra["amestatus"], "B": rb["amestatus"]},
            "dut": {"A": {"static": pa["detail"]["dut_static_pcs"], "trace": pa["detail"]["dut_trace_pcs"]},
                    "B": {"static": pb["detail"]["dut_static_pcs"], "trace": pb["detail"]["dut_trace_pcs"]}},
            "ownership": {"A": [ra["owner_acquire_status"], ra["owner_release_status"], ra["owner_clear_after_release"]],
                          "B": [rb["owner_acquire_status"], rb["owner_release_status"], rb["owner_clear_after_release"]]},
            "input_integrity": {"A": ra["input_integrity"], "B": rb["input_integrity"]},
            "gem5": {"A": [ra["gem5_rc"], ra["gem5_app_exit"], ra["trap"]], "B": [rb["gem5_rc"], rb["gem5_app_exit"], rb["trap"]]},
            "trace_ame_counts": {"A": ra["trace_ame_counts"], "B": rb["trace_ame_counts"]},
            "elf_arch_attr": {"A": pa["detail"]["elf_arch_attr"], "B": pb["detail"]["elf_arch_attr"]},
            "linker_inputs": {"A": ra["link_provenance"]["linker_inputs"], "B": rb["link_provenance"]["linker_inputs"]},
            "driver": {"A": ra["link_provenance"]["driver"], "B": rb["link_provenance"]["driver"]},
        }
        rows.append(row)
    out.write_text(json.dumps(rows, indent=1, sort_keys=True) + "\n")
    for r in rows:
        print(f"{r['case_id'][:40]:40s} {r['legality']:7s} IR={r['llvm_ir_sha256']['equal']} status A/B={r['status']['A']}/{r['status']['B']} "
              f"oracle A/B={r['oracle']['A']['status']}/{r['oracle']['B']['status']} outs_eq={r['actual_outs_equal']} elf_eq={r['elf_identical']} "
              f"dut_eq={r['dut']['A']['trace']==r['dut']['B']['trace']} own_eq={r['ownership']['A']==r['ownership']['B']}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("freeze"); f.add_argument("--out", type=Path, required=True)
    c = sub.add_parser("compare"); c.add_argument("--run-a", type=Path, required=True); c.add_argument("--run-b", type=Path, required=True)
    c.add_argument("--group", required=True, choices=("phase2", "phase4")); c.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.cmd == "freeze":
        return freeze(a.out)
    return compare(a.run_a.resolve(strict=True), a.run_b.resolve(strict=True), a.group, a.out)


if __name__ == "__main__":
    sys.exit(main())
