// NEGATIVE: ame.mls.rm loads straight into an untyped undef matrix (no ame.msettyp).
// In the ISA the matrix register must have a type before it is used.
// OBSERVED (buddy v0.1.8): verify/lower/translate/llc all ACCEPT; the assembly
// has "mls.rm m0, a0" with no preceding "msettyp m0".

!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mcolgather_ew(
      %dst_ptr: !llvm.ptr,
      %src_ptr: !llvm.ptr,
      %idx_ptr: !llvm.ptr,
      %out_ptr: !llvm.ptr
  ) {
    %signed_i32 = arith.constant 1073741856 : i64

    // FAULT: no ame.msettyp for the destination matrix.
    %d0 = llvm.mlir.undef : !m
    %dst = ame.mls.rm %d0, %dst_ptr : (!m, !llvm.ptr) -> !m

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
