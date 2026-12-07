#!/usr/bin/env python3
"""R7-EXP-002: compile-only sweep of the R7-001 fix (--code-model=medium for buddy-llc) over ALL Phase-2 cases.

No link, no gem5, no historical file is written.  For every case of the historical run
results/phase2_runs/r7-p2-20261207T032243Z the Buddy chain  lower -> translate -> llc -> assemble  is re-executed
from the committed case inputs (tests/phase2) with the patched runner (src/runner/run_phase2.py) in a scratch
directory, and the resulting buddy.o is compared by SHA-256 with the historical buddy.o:

  * a case WITHOUT a constant pool must give a byte-identical object (the fix must be a no-op there);
  * the 3 R7-001 cases (with a constant pool) are expected to CHANGE (lui %hi -> auipc %pcrel_hi).

The link and gem5 commands are intercepted inside the runner's run() function.  The interception is installed
ONCE per worker PROCESS (process pool, never a thread pool): the runner keeps run() in a module global, so a
thread pool would let one worker overwrite another worker's interception.  Scratch objects are deleted after
hashing; only the per-case verdicts are kept.  The historical directory is opened read-only.
"""
import collections
import hashlib
import json
import multiprocessing
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "src", "runner"))

HIST = os.path.join(ROOT, "results/phase2_runs/r7-p2-20261207T032243Z")
SCRATCH = "/tmp/opencode/exp002_scratch"
OUT = os.path.join(ROOT, "results/phase6_isolation/R7-EXP-002")
TIMEOUTS = dict(tool=180, link=240, gem5=240)
_INTERCEPTED = []          # per worker process; single-threaded inside a process


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _install_interception():
    """Replace run_phase2.run for THIS process so that link and gem5 can never execute."""
    import run_phase2 as R
    orig_run = R.run

    def guarded(cmd, log_path=None, timeout=None):
        joined = " ".join(cmd)
        if "gem5.opt" in joined or "llvm-objdump" in joined or "check.c" in joined:
            _INTERCEPTED.append(joined)
            if log_path:   # same file contract as the real run(): the caller reads the log back
                with open(log_path, "w") as f:
                    f.write("$ " + joined + "\n\nNEUTERED (R7-EXP-002 is compile-only: no link, no gem5)\n")
            return 99, "", "NEUTERED (R7-EXP-002 is compile-only: no link, no gem5)\n"
        return orig_run(cmd, log_path, timeout)

    R.run = guarded
    return R


def work(job):
    cid, rel, mode = job
    R = _install_interception()
    del _INTERCEPTED[:]
    case_dir = os.path.join(ROOT, "tests/phase2/cases", rel)
    rec = json.load(open(os.path.join(case_dir, "case.json")))
    hist = json.load(open(os.path.join(HIST, cid, "result.json")))
    opts = list(R.BUDDY_LLC_BASE) + (["--code-model=medium"] if mode == "medium" else [])
    scratch_root = os.path.join(SCRATCH, "%s-%d" % (mode, os.getpid()))
    scratch = os.path.join(scratch_root, cid)
    shutil.rmtree(scratch, ignore_errors=True)
    res = R.process_case(case_dir, rec, scratch_root, TIMEOUTS, False, opts)
    st = res["stages"]
    ok = all(st.get(k) == 0 for k in ("lower", "translate", "llc", "assemble"))
    asm = open(os.path.join(scratch, "buddy.s")).read() if ok else ""
    out = dict(case_id=cid, mode=mode,
               stages={k: st.get(k) for k in ("lower", "translate", "llc", "assemble")},
               buddy_object_sha256=res.get("buddy_object_sha256"),
               llvm_ir_sha256=res.get("llvm_ir_sha256"),
               has_pool_label=".LCPI" in asm,
               has_abs_hi=("lui" in asm and "%hi(.LCPI" in asm),
               has_pcrel_auipc=("%pcrel_hi(.LCPI" in asm),
               intercepted=[dict(sha256=hashlib.sha256(c.encode()).hexdigest(), tail=c[-200:], length=len(c)) for c in _INTERCEPTED],
               any_elf_in_scratch=any(n.endswith(".elf") for n in os.listdir(scratch)) if os.path.isdir(scratch) else False)
    shutil.rmtree(scratch, ignore_errors=True)
    return out


def main():
    # never overwrite a previous result of this experiment (the void first run is kept in void_run1_thread_race/)
    for fn in ("summary.json", "sweep.jsonl"):
        if os.path.exists(os.path.join(OUT, fn)):
            print("refusing to overwrite", os.path.join(OUT, fn))
            return 2
    os.makedirs(OUT, exist_ok=True)
    index = json.load(open(os.path.join(ROOT, "tests/phase2/case_index.json")))
    hist_ids = {e["case_id"] for e in index}
    on_disk = {n for n in os.listdir(HIST) if n.startswith("R7-")}
    assert hist_ids == on_disk, ("case set differs from the historical run", len(hist_ids), len(on_disk))
    jobs = [(e["case_id"], e.get("rel_dir", e["case_id"]), m) for e in index for m in ("default", "medium")]
    # spawn: each worker is a fresh interpreter, so run_phase2.run is patched per process and never shared
    ctx = multiprocessing.get_context("spawn")
    with ctx.Pool(16) as pool:
        results = pool.map(work, jobs, chunksize=8)
    shutil.rmtree(SCRATCH, ignore_errors=True)

    by = {(r["case_id"], r["mode"]): r for r in results}
    rows = []
    for e in index:
        cid = e["case_id"]
        hist = json.load(open(os.path.join(HIST, cid, "result.json")))
        d, m = by[(cid, "default")], by[(cid, "medium")]
        row = dict(case_id=cid, instruction=e["instruction"], dtype=e["dtype"], mode_results={"default": d, "medium": m},
                   historical_buddy_object_sha256=hist["buddy_object_sha256"],
                   historical_buddy_link_status=hist["buddy_link_status"], historical_llvm_ir_sha256=hist["llvm_ir_sha256"])
        row["input_matches_history"] = (sha256_file(os.path.join(ROOT, "tests/phase2/cases", e.get("rel_dir", cid), "input.with-ownership.mlir")) == hist["mlir_sha256"]
                                        and sha256_file(os.path.join(ROOT, "tests/phase2/cases", e.get("rel_dir", cid), "check.c")) == hist["check_c_sha256"])
        row["default_object_equals_history"] = (d["buddy_object_sha256"] == hist["buddy_object_sha256"])
        row["fix_changed_object"] = (m["buddy_object_sha256"] != d["buddy_object_sha256"])
        row["ll_output_identical"] = (d["llvm_ir_sha256"] == m["llvm_ir_sha256"] == hist["llvm_ir_sha256"])
        if m["has_pool_label"]:
            row["verdict"] = "POOL_FIX_CHANGES_OBJECT" if (row["fix_changed_object"] and m["has_pcrel_auipc"] and not m["has_abs_hi"]) else "POOL_UNEXPECTED"
        else:
            row["verdict"] = "NO_POOL_FIX_IS_NOOP" if not row["fix_changed_object"] else "NO_POOL_BUT_OBJECT_CHANGED"
        if not (row["input_matches_history"] and row["default_object_equals_history"] and row["ll_output_identical"]):
            row["verdict"] = "FIDELITY_BROKEN"
        rows.append(row)

    cnt = collections.Counter(r["verdict"] for r in rows)
    pool_cases = sorted(r["case_id"] for r in rows if r["mode_results"]["medium"]["has_pool_label"])
    changed = sorted(r["case_id"] for r in rows if r["fix_changed_object"])
    failed = sorted(r["case_id"] for r in rows for m in ("default", "medium") if any(r["mode_results"][m]["stages"][k] != 0 for k in ("lower", "translate", "llc", "assemble")))
    # With the link step intercepted, link_buddy != 0, so the runner takes its designed Ruyi fallback
    # (link_and_run(ruyi.o, "ruyi", "probe_ruyi.elf")), which is intercepted as well: exactly TWO link commands per
    # run, in that order, and nothing else may ever reach a tool.  Only the tail of each intercepted command is
    # recorded (plus its sha256 and length); the full command is LINK_FLAGS + LINK_TAIL of the runner.
    def is_link(rec, cid, elf):
        # the tail is the last 200 characters of the ~1070-character command: LINK_TAIL + "-o <d>/<elf>";
        # 'check.c' and the object name sit in the middle and are NOT in the tail.
        t = rec["tail"]
        return ("link.ld" in t and t.rstrip().endswith("/%s/%s" % (cid, elf))
                and "gem5.opt" not in t and "llvm-objdump" not in t)
    link_order_ok = all(
        len(r["intercepted"]) == 2
        and is_link(r["intercepted"][0], r["case_id"], "probe.elf")
        and is_link(r["intercepted"][1], r["case_id"], "probe_ruyi.elf")
        and r["intercepted"][1]["length"] - r["intercepted"][0]["length"] == 4      # buddy.o->ruyi.o (-1), probe.elf->probe_ruyi.elf (+5)
        for r in results)
    intercepted = [len(r["intercepted"]) for r in results]
    import run_phase2 as R
    summary = dict(
        experiment="R7-EXP-002", purpose="compile-only sweep of --code-model=medium over all Phase-2 cases",
        n_cases=len(rows), historical_run=HIST,
        buddy_llc=dict(path=R.BUDDY + "/buddy-llc", sha256=sha256_file(R.BUDDY + "/buddy-llc")),
        buddy_opt=dict(path=R.BUDDY + "/buddy-opt", sha256=sha256_file(R.BUDDY + "/buddy-opt")),
        buddy_translate=dict(path=R.BUDDY + "/buddy-translate", sha256=sha256_file(R.BUDDY + "/buddy-translate")),
        old_ruyi_clang=dict(path=R.OLD_RUYI + "/bin/clang", sha256=sha256_file(R.OLD_RUYI + "/bin/clang")),
        runner_sha256=sha256_file(os.path.join(ROOT, "src/runner/run_phase2.py")),
        commands=dict(default=R.BUDDY_LLC_BASE, medium=R.BUDDY_LLC_BASE + ["--code-model=medium"], assemble=R.OLD_MARCH),
        gem5_run=False, link_run=False, historical_files_written=0,
        verdict_counts=dict(cnt), cases_with_any_failed_stage=failed,
        cases_with_constant_pool=dict(n=len(pool_cases), case_ids=pool_cases),
        objects_changed_by_fix=dict(n=len(changed), case_ids=changed),
        predictions=dict(
            P1="default-mode buddy.o == historical buddy.o for ALL 1258 (the refactor of the option list is faithful)",
            P2="medium-mode buddy.o == default-mode buddy.o for every case WITHOUT .LCPI (fix is a no-op)",
            P3="medium-mode buddy.o != default-mode buddy.o for every case WITH .LCPI, and lui %hi(.LCPI is replaced by auipc %pcrel_hi",
            P4="the set of cases with .LCPI is exactly the 3 historical Buddy-link failures",
        ),
    )
    held = dict(
        P1=all(r["default_object_equals_history"] for r in rows),
        P2=all((not r["fix_changed_object"]) for r in rows if not r["mode_results"]["medium"]["has_pool_label"]),
        P3=all((r["fix_changed_object"] and r["mode_results"]["medium"]["has_pcrel_auipc"] and not r["mode_results"]["medium"]["has_abs_hi"]) for r in rows if r["mode_results"]["medium"]["has_pool_label"]),
        P4=set(pool_cases) == {r["case_id"] for r in rows if r["historical_buddy_link_status"] == "FAIL"},
    )
    summary["safety"] = dict(
        interception_scope="per worker process (multiprocessing spawn context); a command is intercepted if it contains check.c, llvm-objdump or gem5.opt",
        n_runs=len(results), link_calls_intercepted=sum(intercepted),
        interception_counts_per_run=dict(collections.Counter(intercepted)),
        expected_per_run=2,
        exactly_two_link_commands_per_run_in_order_buddy_then_ruyi_fallback=link_order_ok,
        any_other_tool_command_intercepted=any(("gem5.opt" in x["tail"] or "llvm-objdump" in x["tail"] or "link.ld" not in x["tail"]) for r in results for x in r["intercepted"]),
        any_elf_produced=any(r["any_elf_in_scratch"] for r in results),
        elf_files_in_output_dir=[n for n in os.listdir(OUT) if n.endswith(".elf")],
        scratch_removed=not os.path.exists(SCRATCH),
    )
    summary["predictions_held"] = held
    with open(os.path.join(OUT, "sweep.jsonl"), "w") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    json.dump(summary, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
    print(json.dumps(dict(n=summary["n_cases"], verdicts=dict(cnt), pool=len(pool_cases), changed=len(changed), held=held, safety=summary["safety"]), indent=1))
    safe = summary["safety"]
    return 0 if (all(held.values()) and not failed and safe["exactly_two_link_commands_per_run_in_order_buddy_then_ruyi_fallback"]
                  and not safe["any_other_tool_command_intercepted"] and not safe["any_elf_produced"]
                  and not safe["elf_files_in_output_dir"]) else 1


if __name__ == "__main__":
    sys.exit(main())
