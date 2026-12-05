// NEGATIVE: third matrix operand replaced by a scalar i64.
// EXPECT: verifier rejects (operand must be AME matrix target-extension type).

!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mcolgather_ew(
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

    // FAULT: ms2 is the i64 descriptor constant, not a matrix.
    %result = ame.mcolgather.ew %dst, %src, %signed_i32 :
        (!m, !m, i64) -> !m

    ame.mss.rm %result, %out_ptr : (!m, !llvm.ptr) -> ()

    return
  }
}
