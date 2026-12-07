// Phase-2 case R7P4-mrowshift_ew_x-f32.structured_ramp.s_high_bits_ignored_3
// mrowshift.ew.x  data=FP32  legality=LEGAL
!m = !llvm.target<"riscv.ztt.matrix", f32, 4, 4>

module {
  func.func @probe_mrowshift_ew_x(
      %src_ptr: !llvm.ptr,
      %out0_ptr: !llvm.ptr
  ) {
    %desc = arith.constant 540016928 : i64  // FP32 0x20300120
    %dst_u = llvm.mlir.undef : !m
    %dst_t = ame.msettyp %dst_u, %desc : (!m, i64) -> !m
    %dst = ame.mls.rm %dst_t, %out0_ptr : (!m, !llvm.ptr) -> !m
    %src_u = llvm.mlir.undef : !m
    %src_t = ame.msettyp %src_u, %desc : (!m, i64) -> !m
    %src = ame.mls.rm %src_t, %src_ptr : (!m, !llvm.ptr) -> !m
    %shift = arith.constant 0xfffffffdfffffffd : i64  // -8589934595
    %result = ame.mrowshift.ew.x %dst, %shift, %src : (!m, i64, !m) -> !m
    ame.mss.rm %result, %out0_ptr : (!m, !llvm.ptr) -> ()
    return
  }

  func.func @ame_test_acquire() -> i64 {
    %zero = arith.constant 0 : i64
    %owner = ame.acquire %zero : (i64) -> i64
    return %owner : i64
  }

  func.func @ame_test_release() {
    ame.release : () -> ()
    return
  }
}
