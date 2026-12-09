module {
  func.func @probe_mcolgather_ew(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: !llvm.ptr) {
    %c1073741856_i64 = arith.constant 1073741856 : i64
    %0 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %1 = ame.mls.rm %0, %arg0 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %2 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %3 = ame.msettyp %2, %c1073741856_i64 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %4 = ame.mls.rm %3, %arg1 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %5 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %6 = ame.msettyp %5, %c1073741856_i64 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %7 = ame.mls.rm %6, %arg2 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %8 = ame.mcolgather.ew %1, %4, %7 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    ame.mss.rm %8, %arg3 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    return
  }
}

