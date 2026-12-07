!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
module {
  llvm.func @f() {
    %u = llvm.mlir.undef : !m
    llvm.return
  }
}
