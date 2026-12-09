
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mcolshift_ew_x(
      %dst_ptr: !llvm.ptr,
      %src_ptr: !llvm.ptr,
      %out_ptr: !llvm.ptr
  ) {
    // i32 descriptor: 0x40000020
    %signed_i32 = arith.constant 1073741856 : i64

    // Initialize destination matrix.
    %d0 = llvm.mlir.undef : !m
    %d1 = ame.msettyp %d0, %signed_i32 :
        (!m, i64) -> !m
    %dst = ame.mls.rm %d1, %dst_ptr :
        (!m, !llvm.ptr) -> !m

    // Initialize and load source matrix.
    %s0 = llvm.mlir.undef : !m
    %s1 = ame.msettyp %s0, %signed_i32 :
        (!m, i64) -> !m
    %src = ame.mls.rm %s1, %src_ptr :
        (!m, !llvm.ptr) -> !m

    // Scalar shift amount: 1.
    %shift = arith.constant 1 : i64

    // R7: Column shift with scalar offset.
    %result = ame.mcolshift.ew.x %dst, %shift, %src :
        (!m, i64, !m) -> !m

    // Store result matrix.
    ame.mss.rm %result, %out_ptr :
        (!m, !llvm.ptr) -> ()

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

