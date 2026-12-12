module {
  func.func @probe_r7_combo_02_mcolzip_only(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: !llvm.ptr) {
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
    ame.mss.rm %7, %arg2 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    ame.mss.rm %8, %arg3 : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    return
  }
  func.func @ame_test_acquire() -> i64 {
    %c0_i64 = arith.constant 0 : i64
    %0 = ame.acquire %c0_i64 : (i64) -> i64
    return %0 : i64
  }
  func.func @ame_test_release() {
    ame.release : () -> ()
    return
  }
}

