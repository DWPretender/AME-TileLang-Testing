// NEGATIVE: ms1 is an i64 matrix while md/ms2 are i32 matrices.
// OBSERVED (buddy v0.1.8): verify/lower/translate/llc all ACCEPT; the IR keeps a
// mixed-type intrinsic but the assembly is identical to the positive probe.

!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
!m64 = !llvm.target<"riscv.ztt.matrix", i64, 4, 4>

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

    // FAULT: source matrix uses the i64 type.
    %s0 = llvm.mlir.undef : !m64
    %s1 = ame.msettyp %s0, %signed_i32 : (!m64, i64) -> !m64
    %src = ame.mls.rm %s1, %src_ptr : (!m64, !llvm.ptr) -> !m64

    %i0 = llvm.mlir.undef : !m
    %i1 = ame.msettyp %i0, %signed_i32 : (!m, i64) -> !m
    %indices = ame.mls.rm %i1, %idx_ptr : (!m, !llvm.ptr) -> !m

    %result = ame.mcolgather.ew %dst, %src, %indices :
        (!m, !m64, !m) -> !m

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
