// NEGATIVE: ame.mcolshift.ew.x receives three matrices; the rs1 operand must be
// a scalar i64.
// EXPECT: verifier rejects (operand #1 must be i64 / signless integer).

!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mcolshift_ew_x(
      %dst_ptr: !llvm.ptr,
      %src_ptr: !llvm.ptr,
      %idx_ptr: !llvm.ptr,
      %out_ptr: !llvm.ptr
  ) {
    %signed_i32 = arith.constant 1073741856 : i64

    %d0 = llvm.mlir.undef : !m
    %d1 = ame.msettyp %d0, %signed_i32 : (!m, i64) -> !m
    %dst = ame.mls.rm %d1, %dst_ptr : (!m, !llvm.ptr) -> !m

    %s0 = llvm.mlir.undef : !m
    %s1 = ame.msettyp %s0, %signed_i32 : (!m, i64) -> !m
    %src = ame.mls.rm %s1, %src_ptr : (!m, !llvm.ptr) -> !m

    %i0 = llvm.mlir.undef : !m
    %i1 = ame.msettyp %i0, %signed_i32 : (!m, i64) -> !m
    %idx = ame.mls.rm %i1, %idx_ptr : (!m, !llvm.ptr) -> !m

    // FAULT: rs1 (shift amount) is a matrix.
    %result = ame.mcolshift.ew.x %dst, %idx, %src :
        (!m, !m, !m) -> !m

    ame.mss.rm %result, %out_ptr : (!m, !llvm.ptr) -> ()

    return
  }
}
