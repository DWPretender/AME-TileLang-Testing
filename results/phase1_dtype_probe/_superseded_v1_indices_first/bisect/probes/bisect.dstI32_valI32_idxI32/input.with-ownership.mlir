!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
module {
  func.func @probe_bisect(%d_ptr: !llvm.ptr, %v_ptr: !llvm.ptr, %i_ptr: !llvm.ptr, %o_ptr: !llvm.ptr) {
    %dd = arith.constant 1073741856 : i64
    %vd = arith.constant 1073741856 : i64
    %id = arith.constant 1073741856 : i64
    %d_u = llvm.mlir.undef : !m
    %d_t = ame.msettyp %d_u, %dd : (!m, i64) -> !m
    %d = ame.mls.rm %d_t, %d_ptr : (!m, !llvm.ptr) -> !m
    %v_u = llvm.mlir.undef : !m
    %v_t = ame.msettyp %v_u, %vd : (!m, i64) -> !m
    %v = ame.mls.rm %v_t, %v_ptr : (!m, !llvm.ptr) -> !m
    %i_u = llvm.mlir.undef : !m
    %i_t = ame.msettyp %i_u, %id : (!m, i64) -> !m
    %i = ame.mls.rm %i_t, %i_ptr : (!m, !llvm.ptr) -> !m
    %r = ame.mrowscatadd.ew %d, %i, %v : (!m, !m, !m) -> !m
    ame.mss.rm %r, %o_ptr : (!m, !llvm.ptr) -> ()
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
