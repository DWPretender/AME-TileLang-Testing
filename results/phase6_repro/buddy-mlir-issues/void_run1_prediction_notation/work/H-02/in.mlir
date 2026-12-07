!m8 = !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
module {
  llvm.func @f() {
    %u = llvm.mlir.undef : !m8
    %c = llvm.mlir.constant(0 : i64) : i64
    %t = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%u, %c) : (!m8, i64) -> !m8
    llvm.return
  }
}
