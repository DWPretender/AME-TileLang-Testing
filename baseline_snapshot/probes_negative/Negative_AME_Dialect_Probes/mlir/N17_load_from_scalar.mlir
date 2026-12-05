// NEGATIVE: ame.mls.rm address operand is a scalar i64 instead of a pointer.
// EXPECT: verifier rejects ("operand #1 must be LLVM pointer in address space 0").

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
    // FAULT: address operand is a scalar.
    %dst = ame.mls.rm %d1, %signed_i32 : (!m, i64) -> !m

    %s0 = llvm.mlir.undef : !m
    %s1 = ame.msettyp %s0, %signed_i32 : (!m, i64) -> !m
    %src = ame.mls.rm %s1, %src_ptr : (!m, !llvm.ptr) -> !m

    %i0 = llvm.mlir.undef : !m
    %i1 = ame.msettyp %i0, %signed_i32 : (!m, i64) -> !m
    %indices = ame.mls.rm %i1, %idx_ptr : (!m, !llvm.ptr) -> !m

    %result = ame.mcolgather.ew %dst, %src, %indices :
        (!m, !m, !m) -> !m

    ame.mss.rm %result, %out_ptr : (!m, !llvm.ptr) -> ()

    return
  }
}
