!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mrowshift_ew_x(
      %dst_ptr: !llvm.ptr,
      %src_ptr: !llvm.ptr,
      %out_ptr: !llvm.ptr
  ) {
    %signed_i32 = arith.constant 1073741856 : i64
    %shift = arith.constant 1 : i64
    %dst_undef = llvm.mlir.undef : !m
    %dst_typed = ame.msettyp %dst_undef, %signed_i32 : (!m, i64) -> !m
    %dst = ame.mls.rm %dst_typed, %dst_ptr : (!m, !llvm.ptr) -> !m
    %src_undef = llvm.mlir.undef : !m
    %src_typed = ame.msettyp %src_undef, %signed_i32 : (!m, i64) -> !m
    %src = ame.mls.rm %src_typed, %src_ptr : (!m, !llvm.ptr) -> !m
    %result = ame.mrowshift.ew.x %dst, %shift, %src : (!m, i64, !m) -> !m
    ame.mss.rm %result, %out_ptr : (!m, !llvm.ptr) -> ()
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
