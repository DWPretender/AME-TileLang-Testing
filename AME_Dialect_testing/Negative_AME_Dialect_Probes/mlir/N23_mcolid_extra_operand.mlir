// NEGATIVE: ame.mcolid.ew is given an extra source matrix operand.
// EXPECT: parser rejects (the op takes only md).

!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mcolid_ew(
      %dst_ptr: !llvm.ptr,
      %src_ptr: !llvm.ptr,
      %out_ptr: !llvm.ptr
  ) {
    %signed_i32 = arith.constant 1073741856 : i64

    %d0 = llvm.mlir.undef : !m
    %d1 = ame.msettyp %d0, %signed_i32 : (!m, i64) -> !m
    %dst = ame.mls.rm %d1, %dst_ptr : (!m, !llvm.ptr) -> !m

    %s0 = llvm.mlir.undef : !m
    %s1 = ame.msettyp %s0, %signed_i32 : (!m, i64) -> !m
    %src = ame.mls.rm %s1, %src_ptr : (!m, !llvm.ptr) -> !m

    // FAULT: mcolid.ew takes a single md operand.
    %result = ame.mcolid.ew %dst, %src : (!m, !m) -> !m

    ame.mss.rm %result, %out_ptr : (!m, !llvm.ptr) -> ()

    return
  }
}
