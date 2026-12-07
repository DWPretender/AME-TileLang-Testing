!m64 = !llvm.target<"riscv.ztt.matrix", i64, 4, 4>
module {
  func.func @probe(%p: !llvm.ptr) {
    %desc = arith.constant 1073741856 : i64
    %u = llvm.mlir.undef : !m64
    %t = ame.msettyp %u, %desc : (!m64, i64) -> !m64
    %v = ame.mls.rm %t, %p : (!m64, !llvm.ptr) -> !m64
    ame.mss.rm %v, %p : (!m64, !llvm.ptr) -> ()
    return
  }
}
