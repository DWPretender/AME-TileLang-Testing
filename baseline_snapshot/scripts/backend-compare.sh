#!/usr/bin/env bash
# Compare two LLVM backends on the same Buddy-emitted LLVM IR (.ll).
#
#   backend A: Buddy-MLIR's own buddy-llc          (-mattr=+m,+xame,+xame-gem5)
#   backend B: RuyiAI-Stack XAME clang (ir input)  (-march=rv64gc_xame +xame-gem5)
#
# Both consume the identical .ll produced by buddy-translate, so any difference
# is attributable to instruction selection / register allocation / scheduling
# in the backend, never to the front end.
#
# Usage: backend-compare.sh <input.ll> [-O<0-3>] [-o <outdir>] [--profile gem5|default]
#   gem5    (default): 4x4 squares, +xame-gem5 — matches AME_gem5 and the isa/ cases
#   default         : 8x8 squares, plain +xame — the upstream ame-operations.mlir shape
# Env:   BUDDY_BIN (default: v0.1.9 release), RUYI_XAME_BIN (default: ruyi-xame build)
set -euo pipefail

ll="${1:?usage: backend-compare.sh <input.ll> [-O<0-3>] [-o outdir]}"
shift || true
opt="-O2"
outdir=""
profile="gem5"
while (( $# )); do
    case "$1" in
        -O*) opt="$1"; shift ;;
        -o)  outdir="$2"; shift 2 ;;
        --profile) profile="$2"; shift 2 ;;
        *)   echo "unknown argument: $1" >&2; exit 2 ;;
    esac
done
# Both backends must see the same scalar feature set, otherwise every ret / add
# /ld differs only because one side emits compressed (2-byte) instructions and
# the other does not. rv64gc_xame ⇒ +m,+a,+f,+d,+c on the buddy side.
case "$profile" in
    gem5)    mattr="+m,+a,+f,+d,+c,+xame,+xame-gem5"; feat_arg=(-Xclang -target-feature -Xclang +xame-gem5); od_mattr="+xame,+xame-gem5" ;;
    default) mattr="+m,+a,+f,+d,+c,+xame";            feat_arg=();                                          od_mattr="+xame" ;;
    *) echo "unknown profile: $profile (gem5|default)" >&2; exit 2 ;;
esac

BUDDY_BIN="${BUDDY_BIN:-/home/dw/AME_Dialect_env/buddy-v0.1.9/bin}"
RUYI_XAME_BIN="${RUYI_XAME_BIN:-/home/dw/AME_Dialect_env/ruyi-xame/build/bin}"
BUDDY_LLC="$BUDDY_BIN/buddy-llc"
RUYI_CLANG="$RUYI_XAME_BIN/clang"
OBJDUMP="$RUYI_XAME_BIN/llvm-objdump"

for t in "$BUDDY_LLC" "$RUYI_CLANG" "$OBJDUMP"; do
    [[ -x "$t" ]] || { echo "[FAIL] tool not found: $t" >&2; exit 2; }
done
[[ -f "$ll" ]] || { echo "[FAIL] no such .ll: $ll" >&2; exit 2; }

stamp="$(date +%Y%m%d-%H%M%S)-$$"
outdir="${outdir:-$(dirname "$ll")/compare.${stamp}}"
mkdir -p "$outdir"
outdir="$(cd "$outdir" && pwd)"
ll="$(readlink -f "$ll")"
base="$(basename "$ll" .ll)"
cp -- "$ll" "$outdir/$base.ll"
ll="$outdir/$base.ll"

# ---------------------------------------------------------------------------
# Stage 1: both backends emit object files from the same IR.
# ---------------------------------------------------------------------------
"$BUDDY_LLC" "$ll" -mtriple=riscv64 -target-abi=lp64 \
    -mattr="$mattr" "$opt" -verify-machineinstrs \
    -filetype=obj -o "$outdir/$base.buddy.o" 2> "$outdir/buddy-llc.log" \
    || { echo "[FAIL] buddy-llc rejected this IR (see $outdir/buddy-llc.log)" >&2; exit 3; }
"$BUDDY_LLC" "$ll" -mtriple=riscv64 -target-abi=lp64 \
    -mattr="$mattr" "$opt" -verify-machineinstrs \
    -filetype=asm -o "$outdir/$base.buddy.s" 2>> "$outdir/buddy-llc.log"

"$RUYI_CLANG" --target=riscv64 -march=rv64gc_xame "${feat_arg[@]}" \
    -Wno-override-module "$opt" -x ir -c "$ll" \
    -o "$outdir/$base.ruyi.o" 2> "$outdir/ruyi-clang.log" \
    || { echo "[FAIL] ruyi clang rejected this IR (see $outdir/ruyi-clang.log)" >&2; exit 4; }
"$RUYI_CLANG" --target=riscv64 -march=rv64gc_xame "${feat_arg[@]}" \
    -Wno-override-module "$opt" -x ir -S "$ll" \
    -o "$outdir/$base.ruyi.s" 2>> "$outdir/ruyi-clang.log"

# ---------------------------------------------------------------------------
# Stage 2: disassemble both objects with one disassembler and compare per
# function on machine code, not on assembly text (pseudo-ops, c.ret vs jalr,
# and comments would otherwise produce spurious diffs).
# ---------------------------------------------------------------------------
"$OBJDUMP" -d --mattr="$od_mattr" --no-show-raw-insn "$outdir/$base.buddy.o" \
    > "$outdir/buddy.dis" 2>/dev/null
"$OBJDUMP" -d --mattr="$od_mattr" --no-show-raw-insn "$outdir/$base.ruyi.o" \
    > "$outdir/ruyi.dis" 2>/dev/null
# Raw encodings for the instruction-word check.
# objdump line: "      90: c410002b \tmcolzip.ew\tm0, m1"
#   → field 1 after ':' is the encoding (hex, no 0x), the text after the tab is
#   mnemonic + operands. Extract with a single awk for both objects.
extract_words() {
    awk '
        /^[0-9a-f]+ <.*>:/ { fn=$2; gsub(/[<>:]/, "", fn); next }
        match($0, /^[ 	]*[0-9a-f]+:[ 	]+([0-9a-f]+)[ 	]+(.*)$/, m) {
            text = m[2]; gsub(/[ 	]+/, " ", text); sub(/ $/, "", text)
            print fn "\t" m[1] "\t" text
        }
    '
}
"$OBJDUMP" -d --mattr="$od_mattr" "$outdir/$base.buddy.o" | extract_words > "$outdir/buddy.words"
"$OBJDUMP" -d --mattr="$od_mattr" "$outdir/$base.ruyi.o"  | extract_words > "$outdir/ruyi.words"
[[ -s "$outdir/buddy.words" && -s "$outdir/ruyi.words" ]] \
    || { echo "[FAIL] objdump produced no words (check --mattr)" >&2; exit 5; }

# ---------------------------------------------------------------------------
# Stage 3: normalise and diff.
#   - drop addresses, branch targets, and absolute symbol offsets
#   - keep mnemonic + operand *shapes* (register names, immediates)
#   - c.ret / ret and compressed-vs-uncompressed forms are folded so that a
#     real difference is never masked by an encoding-width choice
# ---------------------------------------------------------------------------
normalise() {
    sed -E \
        -e 's/^\s*[0-9a-f]+:\s+//' \
        -e 's/<[^>]*>//g' \
        -e 's/\b[0-9a-f]{5,}\b/ADDR/g' \
        -e 's/,?\s*#.*$//' \
        -e 's/\bc\.ret\b/ret/' \
        -e 's/\bc\.jr\b/jr/' \
        -e 's/\bc\.jal\b/jal/' \
        -e 's/\bc\.j\b/j/' \
        -e 's/\bc\.beqz\b/beqz/' \
        -e 's/\bc\.bnez\b/bnez/' \
        -e 's/\bc\.mv\b/mv/' \
        -e 's/\bc\.li\b/li/' \
        -e 's/\bc\.addi\b/addi/' \
        -e 's/\bc\.ld\b/ld/' \
        -e 's/\bc\.sd\b/sd/' \
        -e 's/\s+/ /g' -e 's/^ //' -e 's/ $//'
}

python3 - "$outdir" "$opt" "$profile" <<'PY'
import re, sys, pathlib, collections

out = pathlib.Path(sys.argv[1])
opt = sys.argv[2]
profile = sys.argv[3]

def load(p):
    fn, funcs = None, collections.OrderedDict()
    for line in open(p):
        line = line.rstrip("\n")
        m = re.match(r"^\s*[0-9a-f]+ <(.+)>:$", line)
        if m:
            fn = m.group(1); funcs[fn] = []; continue
        m = re.match(r"^\s*[0-9a-f]+:\s+(.*)$", line)
        if m and fn is not None:
            funcs[fn].append(m.group(1))
    return funcs

def norm(insn):
    insn = re.sub(r"<[^>]*>", "", insn)
    insn = re.sub(r"\b[0-9a-f]{5,}\b", "ADDR", insn)
    insn = re.sub(r",?\s*#.*$", "", insn)
    insn = re.sub(r"^c\.", "", insn)        # compressed vs wide is not a backend bug
    insn = re.sub(r"\s+", " ", insn).strip()
    return insn

def words(p):
    d = collections.OrderedDict()
    for line in open(p):
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 3: continue
        fn, w, text = parts
        d.setdefault(fn, []).append((w, text))
    return d

B, R = load(out/"buddy.dis"), load(out/"ruyi.dis")
WB, WR = words(out/"buddy.words"), words(out/"ruyi.words")
funcs = sorted(set(B) | set(R))

summary = []
identical = 0
for fn in funcs:
    if fn not in B:    summary.append((fn, "ONLY_RUYI", 0, len(R[fn]))); continue
    if fn not in R:    summary.append((fn, "ONLY_BUDDY", len(B[fn]), 0)); continue
    nb = [norm(x) for x in B[fn]]; nr = [norm(x) for x in R[fn]]
    wb = [w for w, _ in WB.get(fn, [])]; wr = [w for w, _ in WR.get(fn, [])]
    if nb == nr and wb == wr:
        identical += 1
        summary.append((fn, "IDENTICAL", len(nb), len(nr)))
    elif nb == nr:
        summary.append((fn, "SAME_INSNS_DIFF_WORDS", len(nb), len(nr)))
    elif len(nb) == len(nr):
        summary.append((fn, "SAME_LENGTH_DIFFERENT", len(nb), len(nr)))
    else:
        summary.append((fn, "DIFFERENT_LENGTH", len(nb), len(nr)))

# XAME-specific view: which matrix instructions each side selected
xame_re = re.compile(r"^(ame\.\w+|(?:m|a)[a-z0-9]+(?:\.[a-z0-9]+)*)\b")
def xame_mnemonics(funcs):
    c = collections.Counter()
    for fn, ins in funcs.items():
        for i in ins:
            n = norm(i)
            m = xame_re.match(n)
            if m and (("." in m.group(1)) or m.group(1).startswith(("mmov","mset","aset","ame"))):
                c[m.group(1)] += 1
    return c
xb, xr = xame_mnemonics(B), xame_mnemonics(R)

lines = []
lines.append(f"# backend compare: {out.name}  opt={opt}  profile={profile}")
lines.append(f"functions: {len(funcs)}  identical(machine code): {identical}")
lines.append("")
lines.append("function\tverdict\tbuddy_insns\truyi_insns")
for fn, v, a, b in summary:
    lines.append(f"{fn}\t{v}\t{a}\t{b}")
lines.append("")
lines.append("XAME/Ztt instructions selected (mnemonic\tbuddy\truyi):")
for mn in sorted(set(xb) | set(xr)):
    lines.append(f"  {mn}\t{xb.get(mn,0)}\t{xr.get(mn,0)}")
(out/"compare.txt").write_text("\n".join(lines) + "\n")

print("\n".join(lines))
n_bad = sum(1 for _, v, _, _ in summary if v != "IDENTICAL")
sys.exit(0 if n_bad == 0 else 1)
PY
