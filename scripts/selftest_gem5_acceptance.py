#!/usr/bin/env python3
"""Negative controls for check_gem5_acceptance.py.

The acceptance checker reports PASS for every case of a successful run.  A
checker that cannot fail proves nothing, so this script copies a few real case
directories to a temporary directory, injects ONE defect per copy, and asserts
that the checker classifies each defect at the expected stage WITH the expected
reason.  Requiring the reason makes every control prove its own check: a defect
that some unrelated check happens to intercept first is reported as MISS.

It never writes to the real results/ tree and never runs the toolchain or gem5.

Usage: python3 -B scripts/selftest_gem5_acceptance.py --suite results/r7-e2e-<id>
Exit 0 iff every injected defect is caught as expected and the unmodified
control copy still passes.
"""
import argparse
import json
from pathlib import Path
import shutil
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import check_gem5_acceptance as C  # noqa: E402

LEGAL = "R7-mcolshift_ew_x-i32.random0"          # EXACT_BITWISE, has an IN_SRC readback line
NEG = "R7-mcolgather_ew-i32.neg_idxdt_i16"       # ILLEGAL: AMESTATUS.UN=1, md sentinel 0xdeadbeef


def edit_json(d, **changes):
    data = C.load(d / "result.json")
    data.update(changes)
    (d / "result.json").write_text(json.dumps(data, indent=1))


def with_stages(d, **changes):
    data = C.load(d / "result.json")
    data["stages"].update(changes)
    (d / "result.json").write_text(json.dumps(data, indent=1))


def flip_byte(path):
    data = bytearray(Path(path).read_bytes())
    data[len(data) // 2] ^= 0x01
    Path(path).write_bytes(bytes(data))


def flip_guest_word(log, prefix):
    """Change one hex word of the first <prefix>= line in the guest capture."""
    path = Path(log)
    lines = path.read_text().splitlines()
    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith(prefix) and "=" in s and not s.startswith("AMESTATUS"):
            k, v = s.split("=", 1)
            words = v.split(",")
            words[0] = "%016x" % (int(words[0], 16) ^ 1)
            lines[i] = line[: len(line) - len(line.lstrip())] + k + "=" + ",".join(words)
            path.write_text("\n".join(lines) + "\n")
            return
    raise AssertionError("no %s line in %s" % (prefix, log))


def flip_result_output(d):
    outs = C.load(d / "result.json")["outs"]
    outs[0][0] ^= 1
    edit_json(d, outs=outs)


def replace_in_log(d, old, new):
    log = d / "run.log"
    text = log.read_text()
    assert old in text, (old, log)
    log.write_text(text.replace(old, new))


def claim_ruyi_fallback(d):
    with_stages(d, link_buddy=1, link_ruyi=0, gem5_ruyi=0)
    edit_json(d, gem5_backend="Ruyi-LLVM")


def remove_result(d):
    (d / "result.json").unlink()


# (name, case, mutation, expected status, expected stage (None for SKIP), expected reason fragment or None)
SCENARIOS = [
    ("unmodified copy still passes", LEGAL, None, "PASS", None, None),
    # ---- recorded result differs from the real guest capture ----
    ("result.json outs word flipped", LEGAL, flip_result_output, "FAIL", "gem5", "differs from guest output"),
    ("result.json amestatus set to UN", LEGAL, lambda d: edit_json(d, amestatus="0x0000000000000001"), "FAIL", "gem5", "differs from guest output"),
    ("trace_dut_hits = 0", LEGAL, lambda d: edit_json(d, trace_dut_hits=0), "FAIL", "gem5", "DUT trace and static PC disagree"),
    ("trace PC does not match static disassembly", LEGAL, lambda d: edit_json(d, trace_pc_matches_static=False), "FAIL", "gem5", "DUT trace and static PC disagree"),
    ("exec.log sha256 altered", LEGAL, lambda d: edit_json(d, exec_log_sha256="0" * 64), "FAIL", "gem5", "full Exec trace hash mismatch"),
    ("owner_release_status altered", LEGAL, lambda d: edit_json(d, owner_release_status="NOT_RUN"), "FAIL", "gem5", "ownership record disagrees"),
    # ---- compilation stage record ----
    ("compile stage lower nonzero", LEGAL, lambda d: with_stages(d, lower=1), "FAIL", "compile", "nonzero or missing compilation stage"),
    ("compile stage llc missing", LEGAL, lambda d: with_stages(d, llc=None), "FAIL", "compile", "nonzero or missing compilation stage"),
    ("ruyi_ir compile stage nonzero", LEGAL, lambda d: with_stages(d, ruyi_ir=2), "FAIL", "compile", "nonzero or missing compilation stage"),
    # ---- build artifacts tampered ----
    ("buddy.ll modified", LEGAL, lambda d: flip_byte(d / "buddy.ll"), "FAIL", "compile", "buddy.ll hash mismatch"),
    ("buddy.o modified", LEGAL, lambda d: flip_byte(d / "buddy.o"), "FAIL", "compile", "buddy.o hash mismatch"),
    ("ruyi.o modified", LEGAL, lambda d: flip_byte(d / "ruyi.o"), "FAIL", "compile", "ruyi.o hash mismatch"),
    ("selected ELF modified", LEGAL, lambda d: flip_byte(d / "probe.elf"), "FAIL", "link", "selected ELF hash mismatch"),
    # ---- link route ----
    ("link_buddy failed, Ruyi fallback claimed without Ruyi artifacts", LEGAL, claim_ruyi_fallback, "FAIL", "link", "No such file"),
    # ---- gem5 process ----
    ("gem5_buddy nonzero", LEGAL, lambda d: with_stages(d, gem5_buddy=1), "FAIL", "gem5", "selected gem5 process returned nonzero"),
    ("gem5 timeout (124)", LEGAL, lambda d: with_stages(d, gem5_buddy=124), "FAIL", "gem5", "selected gem5 process returned nonzero"),
    ("gem5 command line names another ELF", LEGAL, lambda d: replace_in_log(d, "probe.elf", "probe_other.elf"), "FAIL", "gem5", "did not select the recorded ELF"),
    # ---- real guest capture (run.log) ----
    ("guest OUT word flipped in run.log", LEGAL, lambda d: flip_guest_word(d / "run.log", "OUT"), "FAIL", "gem5", "differs from guest output"),
    ("guest IN_ word flipped in run.log", LEGAL, lambda d: flip_guest_word(d / "run.log", "IN_"), "FAIL", "gem5", "guest input readback missing or changed"),
    ("guest trap line present", LEGAL, lambda d: replace_in_log(d, "RELEASE_DONE", "trap mcause=2\nRELEASE_DONE"), "FAIL", "gem5", "unexpected guest exit or trap"),
    ("ownership not released in run.log", LEGAL, lambda d: replace_in_log(d, "RELEASE_DONE", "RELEASE_SKIPPED"), "FAIL", "gem5", "ownership acquire/release contract"),
    ("guest AMESTATUS UN cleared in run.log (negative case)", NEG,
     lambda d: replace_in_log(d, "AMESTATUS=0x0000000000000001", "AMESTATUS=0x0000000000000000"), "FAIL", "gem5", "differs from guest output"),
    ("guest md sentinel overwritten in run.log (negative case)", NEG,
     lambda d: replace_in_log(d, "deadbeef", "deadbeee"), "FAIL", "gem5", "differs from guest output"),
    # ---- inputs / identity / presence ----
    ("copied check.c modified", LEGAL, lambda d: flip_byte(d / "check.c"), "FAIL", "execution_evidence", "copied input hash mismatch"),
    ("wrong case id in result.json", LEGAL, lambda d: edit_json(d, case_id="R7-someone_else"), "FAIL", "execution_evidence", "wrong case ID"),
    ("result.json missing -> SKIP, never PASS", LEGAL, remove_result, "SKIP", None, "runner result missing"),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--suite", type=Path, required=True)
    ap.add_argument("--tmp", type=Path, default=Path("/tmp/opencode"))
    ap.add_argument("--out", type=Path, default=None, help="optional JSON evidence file (must not exist)")
    a = ap.parse_args()
    suite = a.suite.resolve(strict=True)
    run = suite / "phase2"
    cases = ROOT / "tests" / "phase2"
    index = {e["case_id"]: e for e in C.load(cases / "case_index.json")}
    real_as_relative = C.as_relative
    rows = []
    for name, cid, mutate, want_status, want_stage, want_reason in SCENARIOS:
        tmp = Path(tempfile.mkdtemp(prefix="r7-acc-neg-", dir=a.tmp))
        try:
            d = tmp / "suite" / "phase2" / cid
            shutil.copytree(run / cid, d, ignore=shutil.ignore_patterns("m5out"))
            # The full Exec trace is multi-MB; the copy links the real one read-only instead of duplicating it.
            (d / "m5out").symlink_to(run / cid / "m5out")
            # The checker binds the gem5 command line to the ELF path of the directory it is checking.
            # Relocating the copy therefore relocates the recorded command line too (the same command
            # run from another directory).  This is bookkeeping of the harness, not a verdict rule.
            log = d / "run.log"
            log.write_text(log.read_text().replace(str(run / cid), str(d)))
            if mutate is not None:
                mutate(d)
            # The checker records evidence paths relative to the repository; the copies live outside it.
            # For this process only, paths below the temporary copy are shown relative to the copy root.
            C.as_relative = lambda p, _root=tmp: str(p.relative_to(_root)) if Path(p).is_relative_to(_root) else real_as_relative(p)
            row = C.batch_case("phase2", index[cid], tmp / "suite", cases)
        finally:
            C.as_relative = real_as_relative
            shutil.rmtree(tmp, ignore_errors=True)
        reason = row.get("reason") or ""
        got = [row["status"], row.get("failure_stage")]
        caught = got == [want_status, want_stage] and (want_reason is None or want_reason in reason)
        rows.append({"scenario": name, "case_id": cid, "expected": [want_status, want_stage, want_reason],
                     "got": got + [reason], "caught": caught})
    passed = sum(r["caught"] for r in rows)
    for r in rows:
        print("%s  %-62s -> %-18s %s" % ("OK  " if r["caught"] else "MISS", r["scenario"], r["got"][:2], r["got"][2][:70]))
    print("negative controls: %d / %d classified as expected" % (passed, len(rows)))
    if a.out is not None:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        with a.out.open("x") as f:
            json.dump({"suite": str(a.suite), "n_scenarios": len(rows), "caught": passed, "scenarios": rows}, f, indent=1, sort_keys=True)
            f.write("\n")
    return 0 if passed == len(rows) else 1


if __name__ == "__main__":
    sys.exit(main())
