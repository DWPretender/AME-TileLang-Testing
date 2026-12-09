!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mcolscatmax_ew(
      %dst_ptr: !llvm.ptr,
      %indices_ptr: !llvm.ptr,
      %values_ptr: !llvm.ptr,
      %out_ptr: !llvm.ptr
  ) {
    %signed_i32 = arith.constant 1073741856 : i64
    %dst_undef = llvm.mlir.undef : !m
    %dst_typed = ame.msettyp %dst_undef, %signed_i32 : (!m, i64) -> !m
    %dst = ame.mls.rm %dst_typed, %dst_ptr : (!m, !llvm.ptr) -> !m
    %indices_undef = llvm.mlir.undef : !m
    %indices_typed = ame.msettyp %indices_undef, %signed_i32 : (!m, i64) -> !m
    %indices = ame.mls.rm %indices_typed, %indices_ptr : (!m, !llvm.ptr) -> !m
    %values_undef = llvm.mlir.undef : !m
    %values_typed = ame.msettyp %values_undef, %signed_i32 : (!m, i64) -> !m
    %values = ame.mls.rm %values_typed, %values_ptr : (!m, !llvm.ptr) -> !m
    %result = ame.mcolscatmax.ew %dst, %indices, %values : (!m, !m, !m) -> !m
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
