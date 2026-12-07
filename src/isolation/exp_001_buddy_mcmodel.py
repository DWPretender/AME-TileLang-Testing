#!/usr/bin/env python3
"""Phase 6 isolation experiment R7-EXP-001 (user-approved, 2026-12-07).

Question
--------
Phase 2 recorded 3 cases whose Buddy-LLVM object could NOT be linked
(`R_RISCV_HI20 out of range: 524289`), so only the Ruyi object reached gem5
(D-037).  The recorded root cause is:  buddy-llc is invoked WITHOUT -mcmodel
(default = small / medlow = absolute `lui %hi` addressing of the constant
pool), whereas the Ruyi route and the link step use -mcmodel=medany, and
link.ld places everything at 0x80000000, which absolute HI20 cannot reach.

Design  (A/B, the ONLY variable is -mcmodel; everything else is copied from
src/runner/run_phase2.py verbatim)
---------------------------------------------------------------------------
  A  (default) : buddy-llc <hist buddy.ll> -filetype=asm -mtriple=riscv64 -target-abi=lp64d -mattr=+m,+xame,+xame-gem5
  B  (control) : the same + --code-model=medium   (llc's name for clang's -mcmodel=medany)
                 FIRST ATTEMPT (kept in the record, see experiment.json "design_corrections"): B was run with
                 `-mcmodel=medany` -- that is a clang driver flag, llc rejected it ("Unknown command line
                 argument").  llc's option is --code-model=<tiny|small|kernel|medium|large>; RISC-V small ==
                 medlow (absolute lui %hi), medium == medany (pc-relative auipc).  Nothing else changed.
  then for each:  strip `.attribute 5`  ->  old-Ruyi clang assemble  ->  old-Ruyi clang link
  with the historical LINK_FLAGS / LINK_TAIL (which already contain -mcmodel=medany).

Subjects
  3 link-failed cases (expectation: A fails to link, B links).
  3 negative controls, shift cases WITHOUT a constant pool (expectation: A and B both link
  and produce identical machine code -- shows -mcmodel changes nothing but pool addressing).

Nothing historical is written.  Inputs are read from the Phase-2 run directory; every
output goes to results/phase6_isolation/R7-EXP-001/<case>/<A|B>/.  gem5 is NOT run.

Falsifiable predictions (written down BEFORE the experiment; any mismatch => rc=2 and the
archive step must stop):
  P1  A reproduces `lui ... %hi(.LCPI...)` and the link fails with R_RISCV_HI20 out of range.
  P2  B emits `auipc ... %pcrel_hi` and links successfully.
  P3  B's probe-function machine code equals the historical ruyi.o's (byte-for-byte).
  P4  negative controls: A == B, both link, and A equals the historical buddy.o machine code.
"""
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
BUDDY = "/home/dw/AME_Dialect_env/buddy-v0.1.9/bin"
OLD_RUYI = "/home/dw/AME_gem5-ztt/toolchain/install/bin"
RUNTIME = "/home/dw/AME_gem5-ztt/example/common"
ISA_DIR = "/home/dw/AME_Dialect_testing/isa"
HIST = os.path.join(ROOT, "results/phase2_runs/r7-p2-20261207T032243Z")
OUT = os.path.join(ROOT, "results/phase6_isolation/R7-EXP-001")

OLD_MARCH = ["--target=riscv64-unknown-elf", "-march=rv64gcv_boscztt", "-mboscztt-profile=ame-gem5", "-mabi=lp64d"]
LINK_FLAGS = ["-O2", "-g", "-Wall", "-Wextra", "-Werror", "-ffreestanding", "-fno-builtin", "-mcmodel=medany", "-fno-unwind-tables",
              "-fno-asynchronous-unwind-tables", "-ffunction-sections", "-fdata-sections", "-fno-vectorize", "-fno-slp-vectorize",
              "-DCASE_CUSTOM", "-I" + RUNTIME + "/include", "-I" + ISA_DIR,
              RUNTIME + "/crt0.S", RUNTIME + "/runtime.c", ISA_DIR + "/main.c", ISA_DIR + "/trap.S"]
LINK_TAIL = ["-fuse-ld=lld", "-nostdlib", "-static", "-Wl,-T," + RUNTIME + "/link.ld", "-Wl,--gc-sections", "-Wl,--build-id=none"]
LLC_BASE = ["-filetype=asm", "-mtriple=riscv64", "-target-abi=lp64d", "-mattr=+m,+xame,+xame-gem5"]

SUBJECTS = ["R7-mcolshift_ew_x-i32.random0", "R7-mcolshift_ew_x-u32.random0", "R7-mrowshift_ew_x-f32.random0"]
CONTROLS = ["R7-mcolshift_ew_x-i32.s_0", "R7-mcolshift_ew_x-i32.random1", "R7-mrowshift_ew_x-f32.s_1"]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def run(cmd, log):
    with open(log, "w") as f:
        f.write("$ " + " ".join(cmd) + "\n\n")
        f.flush()
        r = subprocess.run(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT)
    return r.returncode


# --- machine-code helper: the VALIDATED reader from scripts/compare_backends.py is imported, not re-implemented ---
# (a first re-implementation of this reader matched sections by address instead of by st_shndx and returned wrong
#  bytes for every function; it was caught by an equality test against the validated reader on 12 historical
#  objects and removed.  Single source of truth: scripts/compare_backends.py)
_spec = importlib.util.spec_from_file_location("cb_compare_backends", os.path.join(ROOT, "scripts", "compare_backends.py"))
_cb = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_cb)
elf_functions = _cb.elf_functions


def main():
    if os.path.exists(OUT):
        print("refusing to overwrite existing experiment dir:", OUT)
        return 3
    os.makedirs(OUT)
    rec = dict(experiment="R7-EXP-001", date="2026-12-07", approved_by="user (allow isolated reproduction; no gem5; new output dir)",
               toolchain=dict(buddy_llc=BUDDY + "/buddy-llc", old_ruyi_clang=OLD_RUYI + "/clang",
                              buddy_llc_version=subprocess.run([BUDDY + "/buddy-llc", "--version"], capture_output=True, text=True).stdout.strip().splitlines()[1].strip(),
                              old_ruyi_clang_version=subprocess.run([OLD_RUYI + "/clang", "--version"], capture_output=True, text=True).stdout.strip().splitlines()[0].strip()),
               link_script=dict(path=RUNTIME + "/link.ld", sha256=sha(RUNTIME + "/link.ld")),
               params=dict(llc_base=LLC_BASE, only_variable="--code-model=medium (B) vs none = default small (A)", old_march=OLD_MARCH, link_flags=LINK_FLAGS, link_tail=LINK_TAIL),
               design_corrections=["attempt 1 (2026-12-07): arm B was invoked with the clang flag -mcmodel=medany; buddy-llc rejected it "
                                  "('Unknown command line argument -mcmodel=medany' -- that is a clang driver flag, not an llc option). Arm A of that attempt had already reproduced the historical "
                                  "result (llc 0 / assemble 0 / link 1). Corrected to llc's own option --code-model=medium and the whole experiment was re-run; "
                                  "the partial directory of attempt 1 was deleted (it contained only outputs generated by the attempt itself)."],
               gem5_run=False, subjects={}, controls={}, predictions={}, result=None)
    preds = dict(P1=None, P2=None, P3=None, P4=None)

    for cid in SUBJECTS + CONTROLS:
        is_subject = cid in SUBJECTS
        h = os.path.join(HIST, cid)
        ll = h + "/buddy.ll"
        (rec["subjects"] if is_subject else rec["controls"])[cid] = dict(input_buddy_ll=dict(path=os.path.relpath(ll, ROOT), sha256=sha(ll)),
                                                                         historical=dict(buddy_o_sha256=sha(h + "/buddy.o"), ruyi_o_sha256=sha(h + "/ruyi.o")), arms={})
        for arm, extra in (("A_default", []), ("B_medany", ["--code-model=medium"])):
            d = os.path.join(OUT, cid, arm)
            os.makedirs(d)
            s_path, cs_path, o_path, elf_path = d + "/buddy.s", d + "/buddy.clang.s", d + "/buddy.o", d + "/probe.elf"
            rc_llc = run([BUDDY + "/buddy-llc", ll] + LLC_BASE + extra + ["-o", s_path], d + "/llc.log")
            arm_rec = dict(llc_rc=rc_llc, llc_args_extra=extra)
            if rc_llc == 0:
                with open(s_path) as f, open(cs_path, "w") as g:
                    for line in f:
                        if not re.match(r"^\s*\.attribute\s+5\s*,", line):
                            g.write(line)
                rc_asm = run([OLD_RUYI + "/clang"] + OLD_MARCH + ["-c", cs_path, "-o", o_path], d + "/assemble.log")
                arm_rec["assemble_rc"] = rc_asm
                if rc_asm == 0:
                    arm_rec["object_sha256"] = sha(o_path)
                    # relocations of the probe function (evidence)
                    with open(d + "/relocations.txt", "w") as f:
                        subprocess.run([OLD_RUYI + "/llvm-objdump", "-r", o_path], stdout=f, stderr=subprocess.STDOUT)
                    # disassembly (old-Ruyi objdump understands the Buddy-encoded AME instructions)
                    with open(d + "/objdump.txt", "w") as f:
                        subprocess.run([OLD_RUYI + "/llvm-objdump", "-d", "-r", o_path], stdout=f, stderr=subprocess.STDOUT)
                    asm = open(s_path).read()
                    arm_rec["uses_constant_pool"] = ".LCPI" in asm
                    arm_rec["pool_addressing"] = ("lui %hi (absolute, medlow)" if re.search(r"lui\s+\w+,\s*%hi\(\.LCPI", asm)
                                                  else "auipc %pcrel_hi (pc-relative, medany)" if re.search(r"auipc\s+\w+,\s*%pcrel_hi\(\.LCPI", asm)
                                                  else "no pool")
                    rc_link = run([OLD_RUYI + "/clang"] + OLD_MARCH + LINK_FLAGS + ["-I", h, h + "/check.c", o_path] + LINK_TAIL + ["-o", elf_path], d + "/link.log")
                    arm_rec["link_rc"] = rc_link
                    if rc_link != 0:
                        arm_rec["link_error"] = " | ".join(l.strip()[:300] for l in open(d + "/link.log").read().splitlines() if " error:" in l)[:900]
                    else:
                        arm_rec["elf_sha256"] = sha(elf_path)
                        with open(d + "/elf_objdump.txt", "w") as f:
                            subprocess.run([OLD_RUYI + "/llvm-objdump", "-d", "--mattr=+boscztt,+boscztt-ame-gem5", elf_path], stdout=f, stderr=subprocess.STDOUT)
                        # section layout of the linked ELF
                        with open(d + "/elf_sections.txt", "w") as f:
                            subprocess.run([OLD_RUYI + "/llvm-objdump", "-h", elf_path], stdout=f, stderr=subprocess.STDOUT)
            (rec["subjects"] if is_subject else rec["controls"])[cid]["arms"][arm] = arm_rec

    # ---------- evaluate predictions ----------
    def arm(cid, a):
        return (rec["subjects"].get(cid) or rec["controls"][cid])["arms"][a]

    p1 = all(arm(c, "A_default").get("pool_addressing", "").startswith("lui") and arm(c, "A_default").get("link_rc") == 1
             and "R_RISCV_HI20 out of range" in arm(c, "A_default").get("link_error", "") for c in SUBJECTS)
    p2 = all(arm(c, "B_medany").get("pool_addressing", "").startswith("auipc") and arm(c, "B_medany").get("link_rc") == 0 for c in SUBJECTS)
    # P3: machine code of every probe function in B's .o == historical ruyi.o
    p3_detail = {}
    for c in SUBJECTS:
        fb, fr = elf_functions(OUT + "/" + c + "/B_medany/buddy.o"), elf_functions(HIST + "/" + c + "/ruyi.o")
        probes = sorted(k for k in fr if k.startswith("probe_"))
        p3_detail[c] = {k: (fb.get(k) == fr[k], len(fr[k])) for k in probes}
    p3 = all(all(v[0] for v in p3_detail[c].values()) and p3_detail[c] for c in SUBJECTS)
    # P4: controls -- A == B == historical buddy.o, all link
    p4_detail = {}
    for c in CONTROLS:
        fa, fbc, fh = elf_functions(OUT + "/" + c + "/A_default/buddy.o"), elf_functions(OUT + "/" + c + "/B_medany/buddy.o"), elf_functions(HIST + "/" + c + "/buddy.o")
        probes = sorted(k for k in fh if k.startswith("probe_"))
        p4_detail[c] = {k: (fa.get(k) == fbc.get(k), fa.get(k) == fh[k], arm(c, "A_default").get("link_rc"), arm(c, "B_medany").get("link_rc")) for k in probes}
    p4 = all(all(v[0] and v[1] and v[2] == 0 and v[3] == 0 for v in p4_detail[c].values()) for c in CONTROLS)
    rec["predictions"] = dict(P1_A_fails_with_HI20=dict(holds=p1), P2_B_links_with_auipc=dict(holds=p2),
                              P3_B_equals_historical_ruyi=dict(holds=p3, detail=p3_detail), P4_controls_unchanged=dict(holds=p4, detail=p4_detail))
    rec["result"] = "ALL_PREDICTIONS_HOLD" if (p1 and p2 and p3 and p4) else "MISMATCH -- stop and analyse"
    json.dump(rec, open(OUT + "/experiment.json", "w"), indent=1)
    print(json.dumps(rec["predictions"], indent=1, default=str)[:3000])
    print("RESULT:", rec["result"])
    return 0 if rec["result"].startswith("ALL") else 2


if __name__ == "__main__":
    sys.exit(main())
