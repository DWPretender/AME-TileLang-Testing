module {
  llvm.func @ame_matmul(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, %arg3: !llvm.target<"riscv.ztt.acc", i32, 4, 4>, %arg4: i64, %arg5: i64, %arg6: !llvm.ptr, %arg7: !llvm.ptr, %arg8: !llvm.ptr) {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%arg0, %arg4) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %1 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%arg1, %arg4) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %2 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%arg2, %arg4) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %3 = llvm.call_intrinsic "llvm.riscv.ztt.asettyp"(%arg3, %arg5) : (!llvm.target<"riscv.ztt.acc", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.acc", i32, 4, 4>
    %4 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%0, %arg6) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %5 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%1, %arg7) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %6 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%2, %arg8) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %7 = llvm.call_intrinsic "llvm.riscv.ztt.mmov.a.m"(%3, %6) : (!llvm.target<"riscv.ztt.acc", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.target<"riscv.ztt.acc", i32, 4, 4>
    %8 = llvm.call_intrinsic "llvm.riscv.ztt.mmulacc.2d"(%7, %4, %5) : (!llvm.target<"riscv.ztt.acc", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.target<"riscv.ztt.acc", i32, 4, 4>
    %9 = llvm.call_intrinsic "llvm.riscv.ztt.mmov.m.a"(%6, %8) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.acc", i32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%9, %arg8) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    llvm.return
  }
}

