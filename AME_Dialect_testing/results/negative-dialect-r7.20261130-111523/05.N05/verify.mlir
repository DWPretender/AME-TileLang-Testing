module {
  func.func @probe_mcolgather_ew(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: !llvm.ptr) {
    %c1073741856_i64 = arith.constant 1073741856 : i64
    %0 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    %1 = ame.msettyp %0, %c1073741856_i64 : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    %2 = ame.mls.rm %1, %arg0 : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    %3 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    %4 = ame.msettyp %3, %c1073741856_i64 : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    %5 = ame.mls.rm %4, %arg1 : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    %6 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    %7 = ame.msettyp %6, %c1073741856_i64 : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    %8 = ame.mls.rm %7, %arg2 : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    %9 = ame.mcolgather.ew %2, %5, %8 : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    ame.mss.rm %9, %arg3 : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr) -> ()
    return
  }
}

