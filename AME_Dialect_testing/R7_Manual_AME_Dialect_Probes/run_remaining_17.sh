#!/usr/bin/env bash
# Compile-only batch validation for the remaining 17 R7 AME Dialect probes.
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
PILOT_RUN="$PROJECT_ROOT/pilot/run.sh"
PROBE_DIR="$SCRIPT_DIR/mlir"
BUDDY_BIN="${BUDDY_BIN:-$HOME/AME_Dialect_env/buddy-v0.1.8/bin}"
BUDDY_MATTR="${BUDDY_MATTR:-+m,+xame,+xame-gem5}"
LLC_TIMEOUT="${BUDDY_LLC_TIMEOUT:-60s}"
for tool in buddy-opt buddy-translate buddy-llc; do
  if [[ ! -x "$BUDDY_BIN/$tool" ]]; then
    echo "[FAIL] Missing executable: $BUDDY_BIN/$tool" >&2
    echo "Set BUDDY_BIN to the Buddy release bin directory." >&2
    exit 2
  fi
done
if [[ ! -f "$PILOT_RUN" ]]; then
  echo "[FAIL] pilot/run.sh not found: $PILOT_RUN" >&2
  echo "Extract this folder directly under ~/AME_Dialect_testing." >&2
  exit 2
fi
STAMP="$(date +%Y%m%d-%H%M%S)"
RESULTS="$PROJECT_ROOT/results/r7_manual_ame_remaining_17.$STAMP"
mkdir -p "$RESULTS"
SUMMARY="$RESULTS/summary.tsv"
printf 'CASE\tMNEMONIC\tSTATUS\tVERIFY\tLOWER\tINTRINSIC\tLLC\tASM_MATCH\tRESULT_DIR\n' > "$SUMMARY"
PASS=0; FAIL=0; REVIEW=0
shopt -s nullglob
FILES=("$PROBE_DIR"/*.mlir)
shopt -u nullglob
if (( ${#FILES[@]} != 17 )); then
  echo "[FAIL] Expected 17 MLIR files; found ${#FILES[@]} under $PROBE_DIR" >&2
  exit 2
fi
for MLIR in "${FILES[@]}"; do
  FILE="$(basename "$MLIR")"; STEM="${FILE%.mlir}"
  MNEMONIC="${STEM#*_}"; MNEMONIC="${MNEMONIC//_/.}"
  CASE_DIR="$RESULTS/$STEM"; OUT="$CASE_DIR/lower"; mkdir -p "$CASE_DIR"
  STATUS="FAIL"; VRC="NA"; LRC="NA"; IRC="NO"; CRC="NA"; ARC="NO"
  printf '\n============================================================\n[RUN] %s\n============================================================\n' "$MNEMONIC"
  if bash "$PILOT_RUN" verify "$MLIR" > "$CASE_DIR/verify.log" 2>&1; then
    VRC=0; echo '[PASS] verify'
  else
    VRC=$?; STATUS='VERIFY_FAIL'; echo "[FAIL] verify (exit=$VRC)"; tail -30 "$CASE_DIR/verify.log" || true
  fi
  if [[ "$VRC" == 0 ]]; then
    if bash "$PILOT_RUN" lower "$MLIR" "$OUT" > "$CASE_DIR/lower-wrapper.log" 2>&1; then
      LRC=0; echo '[PASS] lower/translate command'
    else
      LRC=$?; STATUS='LOWER_FAIL'; echo "[FAIL] lower (exit=$LRC)"; tail -40 "$CASE_DIR/lower-wrapper.log" || true
    fi
  fi
  if [[ "$VRC" == 0 && "$LRC" == 0 ]]; then
    if [[ -s "$OUT/buddy.ll" ]] && grep -Fq "@llvm.riscv.ztt.${MNEMONIC}" "$OUT/buddy.ll"; then
      IRC='YES'; echo "[PASS] LLVM intrinsic llvm.riscv.ztt.${MNEMONIC}"
    else
      STATUS='INTRINSIC_MISSING'; echo "[FAIL] Expected intrinsic missing: llvm.riscv.ztt.${MNEMONIC}"
      grep -nE 'llvm\.riscv\.(ztt|buddy)\.' "$OUT/buddy.ll" 2>/dev/null | head -20 || true
    fi
  fi
  if [[ "$IRC" == YES ]]; then
    ASM="$OUT/stock-xame-gem5.s"; LOG="$OUT/stock-xame-gem5.log"
    ( ulimit -c 0; timeout "$LLC_TIMEOUT" "$BUDDY_BIN/buddy-llc" "$OUT/buddy.ll" -filetype=asm -mtriple=riscv64 -mattr="$BUDDY_MATTR" -verify-machineinstrs -o "$ASM" ) > "$LOG" 2>&1
    CRC=$?
    if [[ "$CRC" == 0 && -s "$ASM" ]]; then
      echo '[PASS] buddy-llc'
      if grep -nF "$MNEMONIC" "$ASM" > "$CASE_DIR/asm-match.txt"; then
        ARC='YES'; STATUS='PASS'; PASS=$((PASS+1)); echo "[PASS] assembly contains $MNEMONIC"; cat "$CASE_DIR/asm-match.txt"
      else
        STATUS='ASM_MISSING'; FAIL=$((FAIL+1)); echo "[FAIL] assembly does not contain $MNEMONIC"
      fi
    else
      STATUS='LLC_FAIL'; echo "[FAIL] buddy-llc (exit=$CRC)"; tail -50 "$LOG" || true
      if grep -qE 'shape does not match|requires xame|LLVM ERROR' "$LOG"; then REVIEW=$((REVIEW+1)); else FAIL=$((FAIL+1)); fi
    fi
  elif [[ "$STATUS" == VERIFY_FAIL || "$STATUS" == LOWER_FAIL || "$STATUS" == INTRINSIC_MISSING ]]; then
    FAIL=$((FAIL+1))
  fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' "$FILE" "$MNEMONIC" "$STATUS" "$VRC" "$LRC" "$IRC" "$CRC" "$ARC" "$CASE_DIR" >> "$SUMMARY"
  echo "[RESULT] $MNEMONIC: $STATUS"
done
echo; echo '================ R7 MANUAL DIALECT SUMMARY ================'
echo "PASS: $PASS"; echo "FAIL: $FAIL"; echo "REVIEW: $REVIEW"; echo "Summary: $SUMMARY"; echo "Results: $RESULTS"; echo '============================================================'
if (( FAIL > 0 || REVIEW > 0 )); then exit 1; fi
