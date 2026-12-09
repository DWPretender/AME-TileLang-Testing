// NEGATIVE: ame.mcolgather.ew with only 2 operands (md, ms1); ms2 missing.
// EXPECT: parser rejects (operand count is fixed by the op's custom assembly format).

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

    %i0 = llvm.mlir.undef : !m
    %i1 = ame.msettyp %i0, %signed_i32 : (!m, i64) -> !m
    %indices = ame.mls.rm %i1, %idx_ptr : (!m, !llvm.ptr) -> !m

    // FAULT: ms2 dropped.
    %result = ame.mcolgather.ew %dst, %src : (!m, !m) -> !m

    ame.mss.rm %result, %out_ptr : (!m, !llvm.ptr) -> ()

    return
  }
}
