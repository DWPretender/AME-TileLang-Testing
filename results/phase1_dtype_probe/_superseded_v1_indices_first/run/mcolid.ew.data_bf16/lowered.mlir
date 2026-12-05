module {
  llvm.func @probe_mcolid_ew(%arg0: !llvm.ptr, %arg1: !llvm.ptr) {
    %0 = llvm.mlir.constant(540016912 : i64) : i64
    %1 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
    %2 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%1, %0) : (!llvm.target<"riscv.ztt.matrix", bf16, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
    %3 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%2, %arg0) : (!llvm.target<"riscv.ztt.matrix", bf16, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
    %4 = llvm.call_intrinsic "llvm.riscv.ztt.mcolid.ew"(%3) : (!llvm.target<"riscv.ztt.matrix", bf16, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%4, %arg1) : (!llvm.target<"riscv.ztt.matrix", bf16, 4, 4>, !llvm.ptr) -> ()
    llvm.return
  }
}

