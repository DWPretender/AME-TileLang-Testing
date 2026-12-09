// Phase-2 case R7P4-mrowid_ew-i32.sentinel
// mrowid.ew  data=Int32  legality=LEGAL
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mrowid_ew(
      %out0_ptr: !llvm.ptr
  ) {
    %desc = arith.constant 1073741856 : i64  // Int32 0x40000020
    %dst_u = llvm.mlir.undef : !m
    %dst_t = ame.msettyp %dst_u, %desc : (!m, i64) -> !m
    %dst = ame.mls.rm %dst_t, %out0_ptr : (!m, !llvm.ptr) -> !m
    %result = ame.mrowid.ew %dst : (!m) -> !m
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
