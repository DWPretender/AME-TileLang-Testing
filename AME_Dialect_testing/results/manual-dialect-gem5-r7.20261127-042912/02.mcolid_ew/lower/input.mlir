!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mcolid_ew(
      %init_ptr: !llvm.ptr,
      %out_ptr: !llvm.ptr
  ) {
    // i32 signed descriptor: 0x40000020
    %signed_i32 = arith.constant 1073741856 : i64

    // Initialize matrix type.
    %seed = llvm.mlir.undef : !m
    %typed = ame.msettyp %seed, %signed_i32 :
        (!m, i64) -> !m

    // Load the initial destination matrix.
    // The input buffer should contain non-zero sentinel values.
    %initial = ame.mls.rm %typed, %init_ptr :
        (!m, !llvm.ptr) -> !m

    // R7: Column index generation.
    %result = ame.mcolid.ew %initial :
        (!m) -> !m

    // Store the result matrix.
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

