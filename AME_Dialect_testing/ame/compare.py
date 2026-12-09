"""Host-side actual-vs-expect comparison for one AME Dialect result directory.

Reads the JSON expectation (never modified) and the guest ACTUAL lines, and
writes compare.txt with a per-word verdict. This is independent of the guest
checker in main.c so a PASS needs both to agree.
"""

import json
from pathlib import Path
import re
import sys


def words(values):
    return [int(v, 0) & 0xFFFFFFFF if isinstance(v, str) else int(v) & 0xFFFFFFFF for v in values]


def main():
    out = Path(sys.argv[1])
    case = json.loads((out / "case.json").read_text(encoding="utf-8"))
    actual_text = (out / "actual.txt").read_text(encoding="utf-8") if (out / "actual.txt").exists() else ""
    actual = {}
    for name, body in re.findall(r"^(m\d) ((?:0x[0-9a-f]{8}\s*)+)$", actual_text, re.M):
        actual[name] = [int(w, 16) for w in body.split()]
    status_m = re.search(r"^amestatus 0x([0-9a-f]+)$", actual_text, re.M)

    lines = [f"case: {case['instruction']}", ""]
    ok = True
    for name, want in case.get("expect", {}).items():
        if name == "amestatus":
            got = int(status_m.group(1), 16) if status_m else None
            exp = int(want, 0) & 0xFFFFFFFFFFFFFFFF if isinstance(want, str) else int(want)
            good = got == exp
            ok &= good
            lines.append(f"{name:<8} expect=0x{exp:x} actual={'0x%x' % got if got is not None else 'MISSING'}  {'OK' if good else 'MISMATCH'}")
            continue
        exp = words(want)
        got = actual.get(name)
        if got is None:
            ok = False
            lines.append(f"{name:<8} actual MISSING")
            continue
        bad = [i for i in range(16) if got[i] != exp[i]]
        ok &= not bad
        lines.append(f"{name:<8} {'OK 16/16' if not bad else 'MISMATCH ' + ','.join(f'[{i}]' for i in bad)}")
        lines.append("         expect " + " ".join(f"{w:08x}" for w in exp))
        lines.append("         actual " + " ".join(f"{w:08x}" for w in got))
        for i in bad:
            lines.append(f"         [{i}] expected=0x{exp[i]:08x} actual=0x{got[i]:08x}")
    lines.append("")
    lines.append("VERDICT " + ("MATCH" if ok else "MISMATCH"))
    (out / "compare.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
