// Phase-1 CONTROL probe: msettyp + mls.rm + mss.rm only (no R7 instruction)
!m = !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
module {
  func.func @probe_control_ls(%in_ptr: !llvm.ptr, %out_ptr: !llvm.ptr) {
    %desc = arith.constant 540016912 : i64
    %a_u = llvm.mlir.undef : !m
    %a_t = ame.msettyp %a_u, %desc : (!m, i64) -> !m
    %a = ame.mls.rm %a_t, %in_ptr : (!m, !llvm.ptr) -> !m
    ame.mss.rm %a, %out_ptr : (!m, !llvm.ptr) -> ()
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
