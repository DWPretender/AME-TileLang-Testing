!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
module {
  func.func @probe(%p: !llvm.ptr) {
    %u = llvm.mlir.undef : !m
    %v = ame.mls.rm %u, %p : (!m, !llvm.ptr) -> !m
    ame.mss.rm %v, %p : (!m, !llvm.ptr) -> ()
    return
  }
}
