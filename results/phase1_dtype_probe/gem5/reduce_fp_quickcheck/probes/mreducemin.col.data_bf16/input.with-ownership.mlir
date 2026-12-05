// Phase-1 reduce+FP quick observation: mreducemin.col data=bf16
!m = !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
module {
  func.func @probe_reduce(%dst_ptr: !llvm.ptr, %src_ptr: !llvm.ptr, %out_ptr: !llvm.ptr) {
    %desc = arith.constant 540016912 : i64
    %du = llvm.mlir.undef : !m
    %dt = ame.msettyp %du, %desc : (!m, i64) -> !m
    %dst = ame.mls.rm %dt, %dst_ptr : (!m, !llvm.ptr) -> !m
    %u = llvm.mlir.undef : !m
    %t = ame.msettyp %u, %desc : (!m, i64) -> !m
    %src = ame.mls.rm %t, %src_ptr : (!m, !llvm.ptr) -> !m
    %r = ame.mreducemin.col %dst, %src : (!m, !m) -> !m
    ame.mss.rm %r, %out_ptr : (!m, !llvm.ptr) -> ()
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
