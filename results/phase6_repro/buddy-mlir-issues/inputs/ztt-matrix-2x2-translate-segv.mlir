!m2 = !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
module {
  llvm.func @f() {
    %u = llvm.mlir.undef : !m2
    llvm.return
  }
}
