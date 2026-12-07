#!/usr/bin/env python3
"""Phase 2 runner: compile every case with BOTH backends from the same .ll,
link, run on AME-gem5 with an Exec trace, and record every evidence field.

Per case directory  <run>/<case_id>/ :
  input.with-ownership.mlir        copy of the case MLIR             (sha256 -> mlir_sha256)
  check.c inputs.json              copy of the case harness / input bytes
  lowered.mlir lower.log           buddy-opt lowering (pilot/run.sh pipeline)
  buddy.ll translate.log           buddy-translate -> LLVM IR        (sha256 -> llvm_ir_sha256)
  buddy.s llc.log                  buddy-llc -mattr=+m,+xame,+xame-gem5
  buddy.clang.s                    .attribute 5 stripped (historical route)
  buddy.o assemble.log             old-Ruyi clang assembles buddy.s  (sha256 -> buddy_object_sha256)
  ruyi.s ruyi.log                  new Ruyi clang -x ir -S -O2 buddy.ll
  ruyi.o ruyi_asm.log              new Ruyi clang assembles ruyi.s  (sha256 -> ruyi_object_sha256)
  probe.elf link.log               historical runtime glue + check.c + buddy.o
  probe.dis                        old-Ruyi llvm-objdump
  run.log                          gem5 console
  m5out/exec.log                   FULL Exec trace (large; deleted after extraction unless --keep-exec-log)
  trace_extract.txt                only the Exec lines of AME instructions (small; in git)
  result.json                      every §18 field + OUT/IN/AMESTATUS lines

<run>/run_meta.json   tool paths, versions, sha256 of gem5/config/runtime glue, run_id, commands
<run>/stages.tsv      one row per case (consumed by scripts/compare_backends.py)
<run>/run_summary.json

The compile/assemble/link/gem5 commands and flags are copied verbatim from
scripts/run_gem5_probe.sh (Phase 1).  Nothing outside --run is written.  No
toolchain binary is modified.  Every case is an independent subprocess tree,
so cases run in parallel without shared state.

Phase-2 status vocabulary (decisions.md D-035) -- never PASS here:
  COMPILE_FAIL_BUDDY / COMPILE_FAIL_RUYI / LINK_FAIL / RUN_FAIL / NOT_RUN
  COMPILED_RUN   all stages ok, DUT hit in the trace, evidence complete (NOT a correctness claim)
  UN_OBSERVED    negative case with amestatus.UN = 1 observed
"""
import argparse
import collections
import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUDDY = "/home/dw/AME_Dialect_env/buddy-v0.1.9/bin"
NEW_RUYI = "/home/dw/AME_Dialect_env/ruyi-xame/build/bin"
OLD_RUYI = "/home/dw/AME_gem5-ztt/toolchain/install"
AME_GEM5 = "/home/dw/AME_gem5-ztt"
RUNTIME = AME_GEM5 + "/example/common"
ISA_DIR = "/home/dw/AME_Dialect_testing/isa"
GEM5 = AME_GEM5 + "/build/RISCV/gem5.opt"
GEM5_CONFIG = AME_GEM5 + "/example/ame_config.py"

OLD_MARCH = ["--target=riscv64-unknown-elf", "-march=rv64gcv_boscztt", "-mboscztt-profile=ame-gem5", "-mabi=lp64d"]
NEW_MARCH = ["--target=riscv64-unknown-elf", "-march=rv64gc_xame", "-Xclang", "-target-feature", "-Xclang", "+xame-gem5",
             "-mabi=lp64d", "-mcmodel=medany", "-O2", "-Wno-override-module", "-x", "ir", "-S"]
NEW_ASM = ["--target=riscv64-unknown-elf", "-march=rv64gc_xame", "-Xclang", "-target-feature", "-Xclang", "+xame-gem5", "-mabi=lp64d"]
# Buddy-llc options.  BUDDY_LLC_BASE is the historical command (run r7-p2-20261207T032243Z); the code model is
# appended by --buddy-code-model (default "medium" = the R7-001 fix).  llc has no -mcmodel option (clang driver
# only); its spelling is --code-model=<tiny|small|kernel|medium|large>.  R7-001 (bugs/R7-001.md, D-055): with the
# default small (medlow) model a 64-bit constant that llc does not synthesise in registers lands in an 8-byte
# constant pool addressed by an ABSOLUTE `lui %hi` + R_RISCV_HI20, which cannot resolve against link.ld's
# ORIGIN = 0x80000000 (observed on the 3 cases of R7-001; which constants need a pool is llc's decision, not a
# rule of this harness); the medium (medany) model emits `auipc %pcrel_hi` exactly like the Ruyi path
# (-mcmodel=medany) and the link step.
BUDDY_LLC_BASE = ["-filetype=asm", "-mtriple=riscv64", "-target-abi=lp64d", "-mattr=+m,+xame,+xame-gem5"]
LINK_FLAGS = ["-O2", "-g", "-Wall", "-Wextra", "-Werror", "-ffreestanding", "-fno-builtin", "-mcmodel=medany", "-fno-unwind-tables",
              "-fno-asynchronous-unwind-tables", "-ffunction-sections", "-fdata-sections", "-fno-vectorize", "-fno-slp-vectorize",
              "-DCASE_CUSTOM", "-I" + RUNTIME + "/include", "-I" + ISA_DIR,
              RUNTIME + "/crt0.S", RUNTIME + "/runtime.c", ISA_DIR + "/main.c", ISA_DIR + "/trap.S"]
LINK_TAIL = ["-fuse-ld=lld", "-nostdlib", "-static", "-Wl,-T," + RUNTIME + "/link.ld", "-Wl,--gc-sections", "-Wl,--build-id=none"]
LOWER = ["--lower-ame", "--expand-strided-metadata", "--convert-arith-to-llvm", "--finalize-memref-to-llvm",
         "--convert-func-to-llvm=use-bare-ptr-memref-call-conv", "--reconcile-unrealized-casts"]
GEM5_CMD = ["-d", "<m5out>", "--debug-flags=Exec", "--debug-file=exec.log", GEM5_CONFIG, "--cpu", "minor", "--mem-size", "128MiB", "--cmd", "<elf>"]

# gem5 Exec-trace mnemonic of every AME instruction the probes contain
# (verified against build/RISCV/arch/riscv/generated/decoder-ns.cc.inc:
#  Ztt_mcolgather_ew("ztt_mcolgather_ew", ...), Ztt_ame_acquire("ztt_ame_acquire", ...))
TRACE_AME = re.compile(r"@\S+\s+:\s+(ztt_[a-z0-9_]+)\s+:")
TRACE_PC = re.compile(r":\s+(0x[0-9a-f]+)\s+@")

_print_lock = threading.Lock()


def log(msg):
    with _print_lock:
        print(msg, flush=True)


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(cmd, log_path=None, timeout=None):
    """Run cmd; return (rc, stdout, stderr).  Never raises on nonzero rc."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        rc, out, err = p.returncode, p.stdout or "", p.stderr or ""
    except subprocess.TimeoutExpired:
        rc, out, err = 124, "", "TIMEOUT after %ss\n" % timeout
    except (FileNotFoundError, OSError) as e:
        rc, out, err = 127, "", "NOT FOUND / cannot exec: %s\n" % e
    if log_path:
        with open(log_path, "w") as f:
            f.write("$ " + " ".join(cmd) + "\n\n" + err + out)
    return rc, out, err


def first_version_line(binpath):
    rc, out, err = run([binpath, "--version"])
    lines = [l.strip() for l in (out + err).splitlines() if l.strip()]
    return lines[1] if rc == 0 and len(lines) > 1 else (lines[0] if lines else "UNKNOWN")


def trace_mnemonic(instruction):
    """mcolgather.ew -> ztt_mcolgather_ew (gem5 class Ztt_mcolgather_ew)."""
    return "ztt_" + instruction.replace(".", "_")


def extract_trace(exec_log, extract_path, instruction):
    """Keep only Exec lines of AME instructions; return (dut_hits, dut_pcs, ame_counts, first_tick)."""
    dut = trace_mnemonic(instruction)
    pat = re.compile(r"@\S+\s+:\s+%s\s+:" % re.escape(dut))
    hits, pcs, counts, tick = 0, [], collections.Counter(), None
    with open(exec_log, "r", errors="replace") as f, open(extract_path, "w") as g:
        g.write("# Exec trace lines of the AME instructions (full trace m5out/exec.log: sha256 in result.json, not in git)\n")
        g.write("# columns: tick : cpu : thread : pc @symbol : mnemonic : class : D=...\n")
        g.write("# DUT mnemonic: %s\n" % dut)
        for line in f:
            m = TRACE_AME.search(line)
            if not m:
                continue
            g.write(line)
            counts[m.group(1)] += 1
            if pat.search(line):
                hits += 1
                pc = TRACE_PC.search(line)
                if pc:
                    pcs.append(pc.group(1))
                if tick is None:
                    tick = line.split(":")[0].strip()
    return hits, sorted(set(pcs)), dict(counts), tick


def parse_guest(runlog):
    """Pull the guest's evidence lines out of the gem5 console log."""
    d = dict(amestatus=None, acquire=None, own_after=None, release_done=False, outs=[], ins=[], trap=None, app_exit=None, n4uds=None)
    for line in runlog.splitlines():
        s = line.strip()
        if s.startswith("AMESTATUS="):
            d["amestatus"] = s.split("=", 1)[1]
        elif s.startswith("ACQUIRE "):
            d["acquire"] = s.split("=", 1)[1]
        elif s.startswith("AMEOWN_AFTER="):
            d["own_after"] = s.split("=", 1)[1]
        elif s == "RELEASE_DONE":
            d["release_done"] = True
        elif s.startswith("OUT") and "=" in s:
            k, v = s.split("=", 1)
            while len(d["outs"]) <= int(k[3:]):
                d["outs"].append(None)
            d["outs"][int(k[3:])] = [int(x, 16) for x in v.split(",") if x]
        elif s.startswith("IN_") and "=" in s:
            k, v = s.split("=", 1)
            d["ins"].append((k[3:], [int(x, 16) for x in v.split(",") if x]))
        elif s.startswith("trap mcause="):
            d["trap"] = s
        elif "semi:" in s and "ADP_Stopped_" in s:
            d["app_exit"] = s.split("semi:")[-1].split(" ")[0]
        elif s.startswith("N=4 UDS=32"):
            d["n4uds"] = s
    return d


def _hex(v):
    try:
        return int(v, 16)
    except (TypeError, ValueError):
        return None


def process_case(case_dir, rec, run_root, timeouts, keep_exec_log, buddy_llc_opts=None):
    """buddy_llc_opts: full option list for buddy-llc (BUDDY_LLC_BASE + code model); None = historical default."""
    cid = rec["case_id"]
    d = os.path.join(run_root, cid)
    os.makedirs(d, exist_ok=True)
    res = dict(case_id=cid, instruction=rec["instruction"], dtype=rec["dtype"], index_dtype=rec["index_dtype"],
               legality=rec["legality"], stages={})
    st = res["stages"]
    src_mlir = os.path.join(case_dir, "input.with-ownership.mlir")
    for fn in ("input.with-ownership.mlir", "check.c", "inputs.json", "case.json"):
        shutil.copyfile(os.path.join(case_dir, fn), os.path.join(d, fn))
    res["mlir_sha256"] = sha256_file(src_mlir)
    res["check_c_sha256"] = sha256_file(os.path.join(case_dir, "check.c"))
    res["inputs_json_sha256"] = sha256_file(os.path.join(case_dir, "inputs.json"))

    # 1 lower  (pilot/run.sh pipeline)
    rc, _, _ = run([BUDDY + "/buddy-opt", src_mlir] + LOWER + ["-o", d + "/lowered.mlir"], d + "/lower.log", timeouts["tool"])
    st["lower"] = rc
    # 2 translate  (buddy-translate writes the IR to stdout)
    if rc == 0:
        rc, out, err = run([BUDDY + "/buddy-translate", "--buddy-to-llvmir", d + "/lowered.mlir"], None, timeouts["tool"])
        with open(d + "/translate.log", "w") as f:
            f.write("$ buddy-translate --buddy-to-llvmir lowered.mlir > buddy.ll\n\n" + err)
        with open(d + "/buddy.ll", "w") as f:
            f.write(out)
        st["translate"] = rc if (rc == 0 and out.strip()) else (rc or 1)
    # 3a Buddy backend:  llc -> strip .attribute 5 -> old-Ruyi assembler
    if st.get("translate") == 0:
        res["llvm_ir_sha256"] = sha256_file(d + "/buddy.ll")
        llc_opts = buddy_llc_opts if buddy_llc_opts is not None else BUDDY_LLC_BASE
        rc, _, _ = run([BUDDY + "/buddy-llc", d + "/buddy.ll"] + llc_opts + ["-o", d + "/buddy.s"], d + "/llc.log", timeouts["tool"])
        st["llc"] = rc
        if rc == 0:
            with open(d + "/buddy.s") as f, open(d + "/buddy.clang.s", "w") as g:
                for line in f:
                    if not re.match(r"^\s*\.attribute\s+5\s*,", line):
                        g.write(line)
            rc, _, _ = run([OLD_RUYI + "/bin/clang"] + OLD_MARCH + ["-c", d + "/buddy.clang.s", "-o", d + "/buddy.o"],
                           d + "/assemble.log", timeouts["tool"])
            st["assemble"] = rc
            if rc == 0:
                res["buddy_object_sha256"] = sha256_file(d + "/buddy.o")
    # 3b new Ruyi from the SAME .ll:  ir -> asm -> obj
    if st.get("translate") == 0:
        rc, _, _ = run([NEW_RUYI + "/clang"] + NEW_MARCH + [d + "/buddy.ll", "-o", d + "/ruyi.s"], d + "/ruyi.log", timeouts["tool"])
        st["ruyi_ir"] = rc
        if rc == 0:
            rc, _, _ = run([NEW_RUYI + "/clang"] + NEW_ASM + ["-c", d + "/ruyi.s", "-o", d + "/ruyi.o"], d + "/ruyi_asm.log", timeouts["tool"])
            st["ruyi_asm"] = rc
            if rc == 0:
                res["ruyi_object_sha256"] = sha256_file(d + "/ruyi.o")

    def first_fail(keys):
        for k in keys:
            if st.get(k) != 0:
                return k
        return None

    fb = first_fail(["lower", "translate", "llc", "assemble"])
    fr = first_fail(["lower", "translate", "ruyi_ir", "ruyi_asm"])
    res["buddy_compile_status"] = "OK" if fb is None else "FAIL@%s" % fb
    res["ruyi_compile_status"] = "OK" if fr is None else "FAIL@%s" % fr

    # 4 link + gem5.  Primary route = Buddy-LLVM object (historical route, gem5_backend=Buddy-LLVM).
    #    If that LINK fails, fall back to the Ruyi-LLVM object with the SAME old-Ruyi linker/flags and record
    #    gem5_backend=Ruyi-LLVM (§16.2: never claim the Buddy ELF ran).  Both link statuses are kept.
    #    The historical failure of this kind is R7-001 (D-037 wording corrected by D-055): with buddy-llc's
    #    default small code model the 3 cases' shift constants were placed in an 8-byte constant pool addressed by
    #    an ABSOLUTE `lui %hi` / R_RISCV_HI20 that is out of range against link.ld's 0x80000000 layout (medlow);
    #    --code-model=medium (medany, the default of --buddy-code-model) removes it.  It was never an AME
    #    instruction problem.
    def link_and_run(obj, tag, elf_name):
        """link obj -> probe ELF -> objdump -> gem5 with Exec trace.  Returns True on a linked+run ELF."""
        link_log = d + "/link%s.log" % ("" if tag == "buddy" else "_" + tag)
        rc, _, _ = run([OLD_RUYI + "/bin/clang"] + OLD_MARCH + LINK_FLAGS + ["-I", d, d + "/check.c", obj] + LINK_TAIL + ["-o", d + "/" + elf_name],
                       link_log, timeouts["link"])
        st["link_" + tag] = rc
        if rc != 0:
            res["link_error_" + tag] = " | ".join(l.strip()[:200] for l in open(link_log).read().splitlines() if " error:" in l)[:600]
            return False
        res["elf_%s_sha256" % tag] = sha256_file(d + "/" + elf_name)
        rc, dis, err = run([OLD_RUYI + "/bin/llvm-objdump", "-d", "--mattr=+boscztt,+boscztt-ame-gem5", d + "/" + elf_name], None, timeouts["tool"])
        dis_path = d + "/probe%s.dis" % ("" if tag == "buddy" else "_" + tag)
        with open(dis_path, "w") as f:
            f.write(dis)
        res["probe_dis_sha256_" + tag] = sha256_file(dis_path)
        # small, committable evidence: the disassembly of the probe function only (the full ELF disassembly is hash-only)
        fn = re.search(r"^\s*[0-9a-f]+ <probe_[a-z0-9_]+>:\n(?:.*\n)*?(?:\n|\Z)", dis, re.M)
        fn_path = d + "/probe_fn%s.dis" % ("" if tag == "buddy" else "_" + tag)
        with open(fn_path, "w") as f:
            f.write(fn.group(0) if fn else "(probe function not found in disassembly)\n")
        mn = re.escape(rec["instruction"])
        dut_pc_static = ["0x" + x for x in re.findall(r"^\s*([0-9a-f]+):\s+[0-9a-f]+\s+%s\s" % mn, dis, re.M)]
        if os.path.isdir(d + "/m5out"):
            shutil.rmtree(d + "/m5out")
        cmd = [GEM5] + [x.replace("<m5out>", d + "/m5out").replace("<elf>", d + "/" + elf_name) for x in GEM5_CMD]
        rc, out, err = run(cmd, None, timeouts["gem5"])
        with open(d + "/run%s.log" % ("" if tag == "buddy" else "_" + tag), "w") as f:
            f.write("$ " + " ".join(cmd) + "\n\n" + out + err)
        st["gem5_" + tag] = rc
        g = parse_guest(out + err)
        res["gem5_rc"] = rc
        res["gem5_app_exit"] = g["app_exit"]
        res["gem5_profile_line"] = g["n4uds"]
        res["amestatus"] = g["amestatus"]
        res["acquire_owner"] = g["acquire"]
        res["ameown_after_release"] = g["own_after"]
        res["release_done"] = g["release_done"]
        res["trap"] = g["trap"]
        res["outs"] = g["outs"]
        res["ins_after"] = g["ins"]
        exec_log = d + "/m5out/exec.log"
        if os.path.exists(exec_log):
            res["exec_log_sha256"] = sha256_file(exec_log)
            res["exec_log_bytes"] = os.path.getsize(exec_log)
            hits, pcs, counts, tick = extract_trace(exec_log, d + "/trace_extract.txt", rec["instruction"])
            res["trace_dut_hits"] = hits
            res["trace_dut_pcs"] = pcs
            res["trace_ame_counts"] = counts
            res["trace_first_tick"] = tick
            res["dut_pc_static"] = dut_pc_static
            res["trace_pc_matches_static"] = (sorted(set(dut_pc_static)) == pcs)
            if not keep_exec_log:
                os.remove(exec_log)
        return True

    if st.get("assemble") == 0:
        link_and_run(d + "/buddy.o", "buddy", "probe.elf")
    ran = any(st.get("link_" + t) == 0 for t in ("buddy", "ruyi"))
    if not ran and st.get("ruyi_asm") == 0:
        link_and_run(d + "/ruyi.o", "ruyi", "probe_ruyi.elf")
    backend = "Buddy-LLVM" if st.get("link_buddy") == 0 else ("Ruyi-LLVM" if st.get("link_ruyi") == 0 else None)
    res["gem5_backend"] = backend or "n/a"
    res["buddy_link_status"] = "OK" if st.get("link_buddy") == 0 else ("FAIL" if st.get("link_buddy") is not None else "NOT_RUN")
    res["ruyi_link_status"] = "OK" if st.get("link_ruyi") == 0 else ("NOT_RUN (Buddy ELF ran; Ruyi object compared only)" if st.get("ruyi_asm") == 0 and backend == "Buddy-LLVM" else ("FAIL" if st.get("link_ruyi") is not None else "NOT_RUN"))
    # aggregate stage view for stages.tsv: the route that actually produced the ELF (buddy preferred)
    st["link"] = st.get("link_buddy") if st.get("link_buddy") == 0 else st.get("link_ruyi")
    st["gem5"] = st.get("gem5_buddy") if st.get("link_buddy") == 0 else st.get("gem5_ruyi")

    # ownership statuses (§17): acquire helper is ame_test_acquire (ame.acquire), release helper ame_test_release (ame.release)
    own = _hex(res.get("acquire_owner"))
    res["owner_acquire_status"] = "OK" if (own is not None and (own & 1)) else ("FAIL" if own is not None else "NOT_RUN")
    res["owner_release_status"] = "OK" if res.get("release_done") else "NOT_RUN"
    oa = _hex(res.get("ameown_after_release"))
    res["owner_clear_after_release"] = (oa is not None and (oa & 1) == 0)
    # input integrity: the const input arrays read back equal the designed bytes (scatter's in-place dst / zip in-place excluded)
    # readback keys are the upper-cased role names printed by check.c (IN_SRC=, IN_INDICES=, ...)
    designed = {r: list(w) for r, w in rec["inputs"].items()}
    readback = {k.lower(): v for k, v in res.get("ins_after", [])}
    res["input_integrity"] = all(readback[r] == designed[r] for r in readback) if readback else "N/A_NO_INPUTS"   # id ops have no input matrix
    # Phase-2 status (D-035): never PASS here.
    if res["buddy_compile_status"] != "OK":
        res["status"] = "COMPILE_FAIL_BUDDY"
    elif res["ruyi_compile_status"] != "OK":
        res["status"] = "COMPILE_FAIL_RUYI"
    elif st.get("link") != 0:
        res["status"] = "LINK_FAIL_BOTH" if (st.get("link_buddy") not in (0, None) and st.get("link_ruyi") not in (0, None)) else "LINK_FAIL"
    elif st.get("gem5") != 0 or res.get("gem5_app_exit") != "ADP_Stopped_ApplicationExit":
        res["status"] = "RUN_FAIL"
    elif not res.get("trace_dut_hits"):
        res["status"] = "RUN_FAIL"          # DUT never executed
    elif res.get("trap"):
        res["status"] = "RUN_FAIL"
    else:
        res["status"] = "COMPILED_RUN"
        stv = _hex(res.get("amestatus"))
        if rec["legality"] == "ILLEGAL":
            res["status"] = "UN_OBSERVED" if (stv is not None and (stv & 1)) else "COMPILED_RUN"
            res["un_expected_but_not_observed"] = not (stv is not None and (stv & 1))
    res["gem5_status"] = ("EXECUTED_DUT_HIT" if res.get("trace_dut_hits") else "EXECUTED_NO_DUT_HIT") if st.get("gem5") == 0 else \
                         ("GEM5_FAIL" if st.get("gem5") is not None else "NOT_RUN")
    json.dump(res, open(d + "/result.json", "w"), indent=1)
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", required=True, help="dir from gen_cases.py (contains cases/ and case_index.json)")
    ap.add_argument("--run", required=True, help="run dir (must not exist)")
    ap.add_argument("--only", default="", help="comma-separated case_ids")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--keep-exec-log", action="store_true")
    ap.add_argument("--buddy-code-model", default="medium",
                    help="llc code model appended to the buddy-llc command: medium (default, R7-001 fix) | default (historical behaviour, run r7-p2-20261207T032243Z)")
    a = ap.parse_args()
    if a.buddy_code_model == "default":
        buddy_llc_opts = list(BUDDY_LLC_BASE)
        run_tag = "r7-p2-cm-default-"
    elif a.buddy_code_model == "medium":
        buddy_llc_opts = BUDDY_LLC_BASE + ["--code-model=medium"]
        run_tag = "r7-p2-cm-medium-"
    else:
        print("unsupported --buddy-code-model (verified values: medium, default):", a.buddy_code_model)
        return 2
    if os.path.exists(a.run):
        print("refusing to reuse existing run dir:", a.run)
        return 2
    os.makedirs(a.run)
    run_id = run_tag + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    index = json.load(open(os.path.join(a.cases, "case_index.json")))
    if a.only:
        want = set(a.only.split(","))
        index = [e for e in index if e["case_id"] in want]
        missing = want - {e["case_id"] for e in index}
        if missing:
            print("unknown case ids:", sorted(missing))
            return 2
    if a.limit:
        index = index[:a.limit]
    timeouts = dict(tool=180, link=240, gem5=240)
    meta = dict(run_id=run_id, started_utc=dt.datetime.now(dt.timezone.utc).isoformat(), cases_root=a.cases, n_cases=len(index), jobs=a.jobs,
                buddy_toolchain_id="Buddy-MLIR v0.1.9 (%s) buddy-opt '%s'" % (BUDDY, first_version_line(BUDDY + "/buddy-opt")),
                ruyi_toolchain_id=dict(new_ruyi="Ruyi XAME clang 24.0.0git, tarball 542365c9 (%s) '%s'" % (NEW_RUYI, first_version_line(NEW_RUYI + "/clang")),
                                       old_ruyi="OpenXiangShan/AME_llvm d51ccae5 '%s'" % first_version_line(OLD_RUYI + "/bin/clang")),
                gem5=dict(path=GEM5, sha256=sha256_file(GEM5), config=GEM5_CONFIG, config_sha256=sha256_file(GEM5_CONFIG),
                          build_info=run([GEM5, "--build-info"])[1].strip()[:400]),
                runtime_glue={k: sha256_file(p) for k, p in (("crt0.S", RUNTIME + "/crt0.S"), ("runtime.c", RUNTIME + "/runtime.c"), ("link.ld", RUNTIME + "/link.ld"),
                                                              ("isa/main.c", ISA_DIR + "/main.c"), ("isa/trap.S", ISA_DIR + "/trap.S"))},
                commands=dict(lower=LOWER, buddy_llc=buddy_llc_opts, buddy_code_model=a.buddy_code_model,
                              old_ruyi_march=OLD_MARCH, new_ruyi_ir=NEW_MARCH, new_ruyi_asm=NEW_ASM, link_flags=LINK_FLAGS, link_tail=LINK_TAIL, gem5=GEM5_CMD),
                gem5_backend="Buddy-LLVM (buddy-llc asm -> old-Ruyi assembler -> link -> gem5; the Ruyi object is compared, NOT run on gem5)",
                profile="ame-gem5 (+xame-gem5)", march_buddy="rv64gcv_boscztt", march_ruyi="rv64gc_xame", mattr="+m,+xame,+xame-gem5", abi="lp64d",
                opt_level=dict(buddy_llc="default / code model %s" % a.buddy_code_model, ruyi_ir="-O2", link="-O2"))
    json.dump(meta, open(os.path.join(a.run, "run_meta.json"), "w"), indent=1)
    tsv_lock = threading.Lock()
    tsv = open(os.path.join(a.run, "stages.tsv"), "w")
    tsv.write("probe\top\tdata_dtype\tindex_dtype\tlegality\tlower\ttranslate\tllc\tassemble\tru yi_ir\tru yi_asm\tlink\tgem5\tstatus\n".replace("ru yi_", "ruyi_"))
    results = []
    t0 = time.time()

    def work(e):
        cdir = os.path.join(a.cases, "cases", e.get("rel_dir", e["case_id"]))
        rec = json.load(open(os.path.join(cdir, "case.json")))
        return process_case(cdir, rec, a.run, timeouts, a.keep_exec_log, buddy_llc_opts)

    with cf.ThreadPoolExecutor(max_workers=a.jobs) as ex:
        for i, r in enumerate(ex.map(work, index)):
            results.append(r)
            s = r["stages"]
            with tsv_lock:
                tsv.write("\t".join(str(x) for x in [r["case_id"], r["instruction"], r["dtype"], r["index_dtype"], r["legality"],
                                                     s.get("lower", "NA"), s.get("translate", "NA"), s.get("llc", "NA"), s.get("assemble", "NA"),
                                                     s.get("ruyi_ir", "NA"), s.get("ruyi_asm", "NA"), s.get("link", "NA"), s.get("gem5", "NA"), r["status"]]) + "\n")
                tsv.flush()
            if (i + 1) % 50 == 0 or i + 1 == len(index):
                log("[%d/%d] %.0fs  last=%s %s" % (i + 1, len(index), time.time() - t0, r["case_id"], r["status"]))
    tsv.close()
    summary = dict(run_id=run_id, n=len(results), elapsed_s=round(time.time() - t0, 1),
                   status=dict(collections.Counter(r["status"] for r in results)),
                   backend_compare_verdicts="run scripts/compare_backends.py --run <run>  (writes backend_compare.json)")
    json.dump(summary, open(os.path.join(a.run, "run_summary.json"), "w"), indent=1)
    log(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
