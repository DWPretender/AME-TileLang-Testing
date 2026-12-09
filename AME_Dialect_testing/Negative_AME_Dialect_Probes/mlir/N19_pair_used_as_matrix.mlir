// NEGATIVE: the !pair result of ame.mcolunzip.ew is passed to ame.mss.rm
// without llvm.extractvalue.
// EXPECT: verifier rejects ("operand #0 must be AME matrix target-extension type").

!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
!pair = !llvm.struct<(!m, !m)>

module {
  func.func @probe_mcolunzip_ew(
      %in0_ptr: !llvm.ptr,
      %in1_ptr: !llvm.ptr,
      %out0_ptr: !llvm.ptr,
      %out1_ptr: !llvm.ptr
  ) {
    %signed_i32 = arith.constant 1073741856 : i64
    %dst0_undef = llvm.mlir.undef : !m
    %dst0_typed = ame.msettyp %dst0_undef, %signed_i32 : (!m, i64) -> !m
    %dst0 = ame.mls.rm %dst0_typed, %in0_ptr : (!m, !llvm.ptr) -> !m
    %dst1_undef = llvm.mlir.undef : !m
    %dst1_typed = ame.msettyp %dst1_undef, %signed_i32 : (!m, i64) -> !m
    %dst1 = ame.mls.rm %dst1_typed, %in1_ptr : (!m, !llvm.ptr) -> !m
    %result = ame.mcolunzip.ew %dst0, %dst1 : (!m, !m) -> !pair
    // FAULT: the pair is stored directly instead of being split first.
    ame.mss.rm %result, %out0_ptr : (!pair, !llvm.ptr) -> ()
    %result1 = llvm.extractvalue %result[1] : !pair
    ame.mss.rm %result1, %out1_ptr : (!m, !llvm.ptr) -> ()
    return
  }
}
