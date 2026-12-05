// Phase-1 operand-order discrimination probe (spec: md, ms1=values, ms2=indices)
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
module {
  func.func @probe_order(%dst_ptr: !llvm.ptr, %a_ptr: !llvm.ptr, %b_ptr: !llvm.ptr, %out_ptr: !llvm.ptr) {
    %d = arith.constant 1073741856 : i64
    %dst_u = llvm.mlir.undef : !m
    %dst_t = ame.msettyp %dst_u, %d : (!m, i64) -> !m
    %dst = ame.mls.rm %dst_t, %dst_ptr : (!m, !llvm.ptr) -> !m
    %a_u = llvm.mlir.undef : !m
    %a_t = ame.msettyp %a_u, %d : (!m, i64) -> !m
    %a = ame.mls.rm %a_t, %a_ptr : (!m, !llvm.ptr) -> !m
    %b_u = llvm.mlir.undef : !m
    %b_t = ame.msettyp %b_u, %d : (!m, i64) -> !m
    %b = ame.mls.rm %b_t, %b_ptr : (!m, !llvm.ptr) -> !m
    %r = ame.mrowscatadd.ew %dst, %a, %b : (!m, !m, !m) -> !m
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
