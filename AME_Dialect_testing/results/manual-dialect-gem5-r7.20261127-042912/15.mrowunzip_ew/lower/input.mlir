!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
!pair = !llvm.struct<(!m, !m)>

module {
  func.func @probe_mrowunzip_ew(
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
    %result = ame.mrowunzip.ew %dst0, %dst1 : (!m, !m) -> !pair
    %result0 = llvm.extractvalue %result[0] : !pair
    %result1 = llvm.extractvalue %result[1] : !pair
    ame.mss.rm %result0, %out0_ptr : (!m, !llvm.ptr) -> ()
    ame.mss.rm %result1, %out1_ptr : (!m, !llvm.ptr) -> ()
    return
  }


  // Test-only AME ownership helpers. These are AME Dialect operations.
  func.func @ame_test_acquire() -> i64 {
    %ame_test_zero = arith.constant 0 : i64
    %ame_test_owner = ame.acquire %ame_test_zero : (i64) -> i64
    return %ame_test_owner : i64
  }

  func.func @ame_test_release() {
    ame.release : () -> ()
    return
  }
}
