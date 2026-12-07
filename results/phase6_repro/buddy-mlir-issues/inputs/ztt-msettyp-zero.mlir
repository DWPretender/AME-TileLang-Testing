!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
module {
  func.func @probe(%p: !llvm.ptr) {
    %zero = arith.constant 0 : i64
    %u = llvm.mlir.undef : !m
    %t = ame.msettyp %u, %zero : (!m, i64) -> !m
    %v = ame.mls.rm %t, %p : (!m, !llvm.ptr) -> !m
    ame.mss.rm %v, %p : (!m, !llvm.ptr) -> ()
    return
  }
}
