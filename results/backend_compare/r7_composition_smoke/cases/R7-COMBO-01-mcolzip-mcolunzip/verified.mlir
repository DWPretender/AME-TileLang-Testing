module {
  func.func @probe_r7_combo_01(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: !llvm.ptr) {
    %c1073741856_i64 = arith.constant 1073741856 : i64
    %0 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %1 = ame.msettyp %0, %c1073741856_i64 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %2 = ame.mls.rm %1, %arg0 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %3 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %4 = ame.msettyp %3, %c1073741856_i64 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %5 = ame.mls.rm %4, %arg1 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %6 = ame.mcolzip.ew %2, %5 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)>
    %7 = llvm.extractvalue %6[0] : !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)> 
    %8 = llvm.extractvalue %6[1] : !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)> 
    %9 = ame.mcolunzip.ew %7, %8 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)>
    %10 = llvm.extractvalue %9[0] : !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)> 
    %11 = llvm.extractvalue %9[1] : !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)> 
    ame.mss.rm %10, %arg2 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    ame.mss.rm %11, %arg3 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    return
  }
}

