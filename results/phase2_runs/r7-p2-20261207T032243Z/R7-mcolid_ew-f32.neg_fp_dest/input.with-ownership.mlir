// Phase-2 case R7-mcolid_ew-f32.neg_fp_dest
// mcolid.ew  data=FP32  legality=ILLEGAL
!m = !llvm.target<"riscv.ztt.matrix", f32, 4, 4>

module {
  func.func @probe_mcolid_ew(
      %out0_ptr: !llvm.ptr
  ) {
    %desc = arith.constant 540016928 : i64  // FP32 0x20300120
    %dst_u = llvm.mlir.undef : !m
    %dst_t = ame.msettyp %dst_u, %desc : (!m, i64) -> !m
    %dst = ame.mls.rm %dst_t, %out0_ptr : (!m, !llvm.ptr) -> !m
    %result = ame.mcolid.ew %dst : (!m) -> !m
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
