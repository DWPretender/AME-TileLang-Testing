// Phase-2 case R7-mcolunzip_ew-i32.rt_uz
// mcolunzip.ew  data=Int32  legality=LEGAL
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
!pair = !llvm.struct<(!m, !m)>

module {
  func.func @probe_mcolunzip_ew(
      %dst0_ptr: !llvm.ptr,
      %dst1_ptr: !llvm.ptr,
      %out0_ptr: !llvm.ptr,
      %out1_ptr: !llvm.ptr,
      %out2_ptr: !llvm.ptr,
      %out3_ptr: !llvm.ptr
  ) {
    %desc = arith.constant 1073741856 : i64  // Int32 0x40000020
    %dst0_u = llvm.mlir.undef : !m
    %dst0_t = ame.msettyp %dst0_u, %desc : (!m, i64) -> !m
    %dst0 = ame.mls.rm %dst0_t, %dst0_ptr : (!m, !llvm.ptr) -> !m
    %dst1_u = llvm.mlir.undef : !m
    %dst1_t = ame.msettyp %dst1_u, %desc : (!m, i64) -> !m
    %dst1 = ame.mls.rm %dst1_t, %dst1_ptr : (!m, !llvm.ptr) -> !m
    %result = ame.mcolunzip.ew %dst0, %dst1 : (!m, !m) -> !pair
    %result0 = llvm.extractvalue %result[0] : !pair
    %result1 = llvm.extractvalue %result[1] : !pair
    ame.mss.rm %result0, %out0_ptr : (!m, !llvm.ptr) -> ()
    ame.mss.rm %result1, %out1_ptr : (!m, !llvm.ptr) -> ()
    %chain2 = ame.mcolzip.ew %result0, %result1 : (!m, !m) -> !pair
    %chain2_0 = llvm.extractvalue %chain2[0] : !pair
    %chain2_1 = llvm.extractvalue %chain2[1] : !pair
    ame.mss.rm %chain2_0, %out2_ptr : (!m, !llvm.ptr) -> ()
    ame.mss.rm %chain2_1, %out3_ptr : (!m, !llvm.ptr) -> ()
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
