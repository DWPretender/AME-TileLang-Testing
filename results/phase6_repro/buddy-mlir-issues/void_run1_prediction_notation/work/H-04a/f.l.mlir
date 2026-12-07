module {
  llvm.func @probe(%arg0: !llvm.ptr) {
    %0 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %1 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%0, %arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%1, %arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    llvm.return
  }
}

