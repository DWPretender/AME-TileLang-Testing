#!/usr/bin/env python3
"""Reproduce the 4 historical Buddy-MLIR issues of the old project (issues/buddy-mlir/) in THIS workspace.

Scope (user decision '都执行', item 2): the documented COMPILE-TIME behaviour only -- exit codes, diagnostics and
emitted assembly of buddy-opt / buddy-translate / buddy-llc, exactly with the commands written in the issue
texts.  No gem5 run here: the runtime statements of issues 03 / 04 ("no runtime signal", "amestatus == 1") are
NOT verified by this script and are reported as such.

The repro inputs are copied from the read-only old project into results/phase6_repro/buddy-mlir-issues/inputs/
(sha256 recorded; the copy must equal the source).  Nothing under /home/dw/AME_Dialect_testing is written.
Every command is run with a 120 s timeout; the exit code, stdout, stderr and the sha256 of every produced file
are recorded in results/phase6_repro/buddy-mlir-issues/reproduction.json.

Predictions are registered BEFORE the run (PREDICTIONS below) and evaluated afterwards; the script exits 1 if
any prediction fails, so a disagreement with the historical claims stops the archival instead of being smoothed
over.

Exit-code notation: the issues quote SHELL exit codes (139 = 128 + SIGSEGV, 134 = 128 + SIGABRT).  Python's
subprocess reports a signal-killed child as -signum; shell_rc() converts, and the raw value is kept in the record.
Design correction (first execution, kept under void_run1_prediction_notation/): the predictions were compared with
the raw value and the assembly with a space-separated string, so H-01 / H-02 / H-04b evaluated False although the
tools had behaved exactly as described.  The comparison was corrected (not the observation) and the experiment
executed a second time.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = "/home/dw/AME_Dialect_testing/issues/buddy-mlir"
BUDDY = "/home/dw/AME_Dialect_env/buddy-v0.1.9/bin"
OUT = os.path.join(ROOT, "results/phase6_repro/buddy-mlir-issues")
INPUT_FILES = ["ztt-matrix-2x2-translate-segv.mlir", "ztt-matrix-8x8-llc-abort.ll", "ztt-matrix-8x8-llc-abort.mlir",
               "ztt-matrix-i64-silent.mlir", "ztt-mixed-i32-i64.ll", "ztt-mls-rm-untyped.mlir", "ztt-msettyp-zero.mlir"]
LOWER = ["--lower-ame", "--expand-strided-metadata", "--convert-arith-to-llvm", "--finalize-memref-to-llvm",
         "--convert-func-to-llvm=use-bare-ptr-memref-call-conv", "--reconcile-unrealized-casts"]
LLC = ["-filetype=asm", "-mtriple=riscv64", "-mattr=+m,+xame,+xame-gem5"]

PREDICTIONS = {
    "H-01": dict(expected_rc=dict(verify=0, translate=139), control_rc=dict(verify=0, translate=0),
                 note="issue 01: buddy-opt accepts a 2x2 type (rc 0), buddy-translate --buddy-to-llvmir dies with SIGSEGV (139); the 4x4 control translates (0)"),
    "H-02": dict(expected_rc=dict(verify=0, translate=0, llc_from_mlir_ll=134, llc_from_attached_ll=134),
                 note="issue 02: 8x8 type passes buddy-opt and buddy-translate (0), buddy-llc aborts (134) with 'ZTT matrix shape does not match the selected xame profile'"),
    "H-03a": dict(expected_rc=dict(verify=0, lower=0, translate=0, llc=0), asm_contains=["msettyp", "mls.rm", "mss.rm"],
                  note="issue 03 (a): an i64 matrix compiles silently (all rc 0) to the plain i32 instruction sequence"),
    "H-03b": dict(expected_rc=dict(llc=0), asm_contains=["msettyp", "mls.rm", "mcolgather.ew"],
                  note="issue 03 (b): mixed i32/i64 operands accepted by buddy-llc (0) and emitted as i32"),
    "H-04a": dict(expected_rc=dict(verify=0, lower=0, translate=0, llc=0), asm_contains=["mls.rm"], asm_must_not_contain=["msettyp"],
                  note="issue 04 (a): load into an untyped register compiles (0); asm has mls.rm and no msettyp"),
    "H-04b": dict(expected_rc=dict(verify=0, lower=0, translate=0, llc=0), asm_contains=["msettyp m0, zero", "mls.rm"],
                  note="issue 04 (b): zero descriptor compiles (0); asm has 'msettyp m0, zero'"),
}


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def shell_rc(rc):
    """Python returncode -> the exit code a shell reports (128 + signal number for a killed child)."""
    return 128 - rc if rc < 0 else rc


def run(label, cmd, cwd, log):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=120)
    rec = dict(label=label, cmd=" ".join([os.path.basename(cmd[0])] + cmd[1:]), rc=p.returncode, shell_rc=shell_rc(p.returncode),
               signal=("SIGSEGV" if p.returncode == -11 else ("SIGABRT" if p.returncode == -6 else None)),
               stdout=p.stdout[-4000:], stderr=p.stderr[-4000:])
    log.append(rec)
    print("  %-26s rc=%-4d (shell %d) %s" % (label, p.returncode, shell_rc(p.returncode), (p.stderr.strip().splitlines() or [""])[0][:90]))
    return p.returncode


def main():
    if os.path.exists(os.path.join(OUT, "reproduction.json")):
        print("refusing to overwrite", os.path.join(OUT, "reproduction.json"))
        return 2
    inp = os.path.join(OUT, "inputs")
    os.makedirs(inp, exist_ok=True)
    copied = {}
    for fn in INPUT_FILES:
        shutil.copyfile(os.path.join(SRC, "repro", fn), os.path.join(inp, fn))
        copied[fn] = dict(source=os.path.join(SRC, "repro", fn), source_sha256=sha256_file(os.path.join(SRC, "repro", fn)),
                          copy_sha256=sha256_file(os.path.join(inp, fn)))
        assert copied[fn]["source_sha256"] == copied[fn]["copy_sha256"], fn
    issues = {fn: sha256_file(os.path.join(SRC, fn)) for fn in sorted(os.listdir(SRC)) if fn.endswith(".md")}
    tools = {t: dict(path=BUDDY + "/" + t, sha256=sha256_file(BUDDY + "/" + t)) for t in ("buddy-opt", "buddy-translate", "buddy-llc")}
    log, results, produced = [], {}, {}
    W = os.path.join(OUT, "work")
    shutil.rmtree(W, ignore_errors=True)
    os.makedirs(W)
    B = lambda t: BUDDY + "/" + t   # noqa: E731

    # ---------------- H-01: 2x2 translate segfault (+ 4x4 control written by this script, not from the issue) ----------------
    print("H-01  2x2 translate segfault")
    d = os.path.join(W, "H-01"); os.makedirs(d)
    shutil.copyfile(os.path.join(inp, "ztt-matrix-2x2-translate-segv.mlir"), d + "/in.mlir")
    ctrl = d + "/control-4x4.mlir"
    open(ctrl, "w").write('!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>\nmodule {\n  llvm.func @f() {\n    %u = llvm.mlir.undef : !m\n    llvm.return\n  }\n}\n')
    r = {}
    r["verify"] = run("verify 2x2", [B("buddy-opt"), "in.mlir", "-o", "/dev/null"], d, log)
    r["translate"] = run("translate 2x2", [B("buddy-translate"), "--buddy-to-llvmir", "in.mlir", "-o", "/dev/null"], d, log)
    r["control_verify"] = run("verify 4x4 control", [B("buddy-opt"), "control-4x4.mlir", "-o", "/dev/null"], d, log)
    r["control_translate"] = run("translate 4x4 control", [B("buddy-translate"), "--buddy-to-llvmir", "control-4x4.mlir", "-o", "ctrl.ll"], d, log)
    results["H-01"] = r

    # ---------------- H-02: 8x8 llc abort ----------------
    print("H-02  8x8 llc abort")
    d = os.path.join(W, "H-02"); os.makedirs(d)
    shutil.copyfile(os.path.join(inp, "ztt-matrix-8x8-llc-abort.mlir"), d + "/in.mlir")
    shutil.copyfile(os.path.join(inp, "ztt-matrix-8x8-llc-abort.ll"), d + "/attached.ll")
    r = {}
    r["verify"] = run("verify 8x8", [B("buddy-opt"), "in.mlir", "-o", "/dev/null"], d, log)
    r["translate"] = run("translate 8x8", [B("buddy-translate"), "--buddy-to-llvmir", "in.mlir", "-o", "x8.ll"], d, log)
    r["llc_from_mlir_ll"] = run("llc x8.ll", [B("buddy-llc"), "x8.ll"] + LLC + ["-o", "x8.s"], d, log)
    r["llc_from_attached_ll"] = run("llc attached .ll", [B("buddy-llc"), "attached.ll"] + LLC + ["-o", "x8b.s"], d, log)
    r["translate_equals_attached_ll"] = (os.path.exists(d + "/x8.ll") and os.path.exists(d + "/attached.ll")
                                         and open(d + "/x8.ll").read() == open(d + "/attached.ll").read())
    results["H-02"] = r

    # ---------------- H-03a: i64 matrix silent ----------------
    print("H-03a i64 matrix silent")
    d = os.path.join(W, "H-03a"); os.makedirs(d)
    shutil.copyfile(os.path.join(inp, "ztt-matrix-i64-silent.mlir"), d + "/in.mlir")
    r = {}
    r["verify"] = run("verify i64", [B("buddy-opt"), "in.mlir", "-o", "/dev/null"], d, log)
    r["lower"] = run("lower i64", [B("buddy-opt"), "in.mlir"] + LOWER + ["-o", "a.mlir"], d, log)
    r["translate"] = run("translate i64", [B("buddy-translate"), "--buddy-to-llvmir", "a.mlir", "-o", "a.ll"], d, log)
    r["llc"] = run("llc i64", [B("buddy-llc"), "a.ll"] + LLC + ["-o", "a.s"], d, log)
    results["H-03a"] = r

    # ---------------- H-03b: mixed i32/i64 (backend only) ----------------
    print("H-03b mixed i32/i64")
    d = os.path.join(W, "H-03b"); os.makedirs(d)
    shutil.copyfile(os.path.join(inp, "ztt-mixed-i32-i64.ll"), d + "/in.ll")
    r = {}
    r["llc"] = run("llc mixed", [B("buddy-llc"), "in.ll"] + LLC + ["-o", "b.s"], d, log)
    results["H-03b"] = r

    # ---------------- H-04a / H-04b ----------------
    for tag, fn in (("H-04a", "ztt-mls-rm-untyped"), ("H-04b", "ztt-msettyp-zero")):
        print(tag)
        d = os.path.join(W, tag); os.makedirs(d)
        shutil.copyfile(os.path.join(inp, fn + ".mlir"), d + "/in.mlir")
        r = {}
        r["verify"] = run("verify " + fn, [B("buddy-opt"), "in.mlir", "-o", "/dev/null"], d, log)
        r["lower"] = run("lower " + fn, [B("buddy-opt"), "in.mlir"] + LOWER + ["-o", "f.l.mlir"], d, log)
        r["translate"] = run("translate " + fn, [B("buddy-translate"), "--buddy-to-llvmir", "f.l.mlir", "-o", "f.ll"], d, log)
        r["llc"] = run("llc " + fn, [B("buddy-llc"), "f.ll"] + LLC + ["-o", "f.s"], d, log)
        results[tag] = r

    # ---------------- asm evidence ----------------
    def asm_lines(path):
        return [l.strip() for l in open(path).read().splitlines() if l.strip().startswith(("msettyp", "mls", "mss", "mcolgather"))] if os.path.exists(path) else None
    asm = {"H-03a": asm_lines(W + "/H-03a/a.s"), "H-03b": asm_lines(W + "/H-03b/b.s"), "H-04a": asm_lines(W + "/H-04a/f.s"), "H-04b": asm_lines(W + "/H-04b/f.s")}
    for dp, _, fns in os.walk(W):
        for fn in fns:
            p = os.path.join(dp, fn)
            produced[os.path.relpath(p, OUT)] = sha256_file(p)

    # ---------------- evaluate the pre-registered predictions (shell exit-code notation, as in the issues) ----------------
    def rc_ok(tag, key_map):
        return all(results[tag].get(k) is not None and shell_rc(results[tag][k]) == v for k, v in key_map.items())
    def asm_has(tag, needles, forbid=()):
        a = asm.get(tag)
        if a is None:
            return False
        norm = [" ".join(l.split()) for l in a]          # "msettyp<TAB>m0, zero" -> "msettyp m0, zero"
        return all(any(n in l for l in norm) for n in needles) and not any(any(n in l for l in norm) for n in forbid)
    held = dict(
        H01=(rc_ok("H-01", PREDICTIONS["H-01"]["expected_rc"]) and rc_ok("H-01", {"control_verify": 0, "control_translate": 0})
             and next(x for x in log if x["label"] == "translate 2x2")["signal"] == "SIGSEGV"
             and next(x for x in log if x["label"] == "translate 2x2")["stderr"] == ""),          # "Segmentation fault ... nothing printed"
        H02=(rc_ok("H-02", PREDICTIONS["H-02"]["expected_rc"]) and "ZTT matrix shape does not match the selected xame profile" in
             next(x for x in log if x["label"] == "llc x8.ll")["stderr"]
             and next(x for x in log if x["label"] == "llc x8.ll")["signal"] == "SIGABRT"
             and next(x for x in log if x["label"] == "llc attached .ll")["signal"] == "SIGABRT"),
        H03a=(rc_ok("H-03a", PREDICTIONS["H-03a"]["expected_rc"]) and asm_has("H-03a", PREDICTIONS["H-03a"]["asm_contains"])),
        H03b=(rc_ok("H-03b", PREDICTIONS["H-03b"]["expected_rc"]) and asm_has("H-03b", PREDICTIONS["H-03b"]["asm_contains"])),
        H04a=(rc_ok("H-04a", PREDICTIONS["H-04a"]["expected_rc"]) and asm_has("H-04a", PREDICTIONS["H-04a"]["asm_contains"], PREDICTIONS["H-04a"]["asm_must_not_contain"])),
        H04b=(rc_ok("H-04b", PREDICTIONS["H-04b"]["expected_rc"]) and asm_has("H-04b", PREDICTIONS["H-04b"]["asm_contains"])),
    )
    # "silent": every command of the rc-0 chains (H-03a, H-03b, H-04a, H-04b) printed nothing on stderr
    LABELS = {"H-03a": ["verify i64", "lower i64", "translate i64", "llc i64"], "H-03b": ["llc mixed"],
              "H-04a": ["verify ztt-mls-rm-untyped", "lower ztt-mls-rm-untyped", "translate ztt-mls-rm-untyped", "llc ztt-mls-rm-untyped"],
              "H-04b": ["verify ztt-msettyp-zero", "lower ztt-msettyp-zero", "translate ztt-msettyp-zero", "llc ztt-msettyp-zero"]}
    silent = {t: all(x["stderr"].strip() == "" for x in log if x["label"] in LABELS[t]) for t in LABELS}
    silent["all_commands_recorded"] = all(any(x["label"] == l for x in log) for t in LABELS for l in LABELS[t])
    rep = dict(experiment="R7-REPRO-01", purpose="compile-time reproduction of the 4 historical Buddy-MLIR issues in this workspace",
               exit_code_notation="shell (128 + signal); raw Python returncode kept per command",
               design_correction="first execution compared raw returncodes and space-separated asm; see void_run1_prediction_notation/VOID.md",
               source_readonly=SRC, source_issue_sha256=issues, inputs=copied, tools=tools,
               scope="COMPILE-TIME ONLY (buddy-opt / buddy-translate / buddy-llc). gem5 was NOT run for these inputs; the runtime statements of issues 03/04 are not verified here.",
               commands=dict(LOWER=LOWER, LLC=LLC), predictions=PREDICTIONS, predictions_held=held, all_held=all(held.values()),
               results=results, asm_evidence=asm, silent_chains=silent, command_log=log, produced_files_sha256=produced,
               translate_8x8_equals_attached_ll=results["H-02"]["translate_equals_attached_ll"])
    json.dump(rep, open(os.path.join(OUT, "reproduction.json"), "w"), indent=1)
    print("\npredictions held:", held)
    print("silent (no stderr) for the rc-0 chains:", silent)
    print("ALL HELD" if all(held.values()) else "DISAGREEMENT WITH THE HISTORICAL CLAIMS -- stop and analyse")
    return 0 if (all(held.values()) and all(v for k, v in silent.items() if k != "all_commands_recorded") and silent["all_commands_recorded"]) else 1


if __name__ == "__main__":
    sys.exit(main())
