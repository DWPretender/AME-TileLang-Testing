module {
  llvm.func @probe_mcolgather_ew(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: !llvm.ptr) {
    %0 = llvm.mlir.constant(1073741856 : i64) : i64
    %1 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
    %2 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%1, %0) : (!llvm.target<"riscv.ztt.matrix", i32, 2, 2>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
    %3 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%2, %arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 2, 2>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
    %4 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%1, %0) : (!llvm.target<"riscv.ztt.matrix", i32, 2, 2>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
    %5 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%4, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 2, 2>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
    %6 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%1, %0) : (!llvm.target<"riscv.ztt.matrix", i32, 2, 2>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
    %7 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%6, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 2, 2>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
    %8 = llvm.call_intrinsic "llvm.riscv.ztt.mcolgather.ew"(%3, %5, %7) : (!llvm.target<"riscv.ztt.matrix", i32, 2, 2>, !llvm.target<"riscv.ztt.matrix", i32, 2, 2>, !llvm.target<"riscv.ztt.matrix", i32, 2, 2>) -> !llvm.target<"riscv.ztt.matrix", i32, 2, 2>
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%8, %arg3) : (!llvm.target<"riscv.ztt.matrix", i32, 2, 2>, !llvm.ptr) -> ()
    llvm.return
  }
}

