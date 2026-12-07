module {
  llvm.func @probe_mcolscatmax_ew(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: !llvm.ptr) {
    %0 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %1 = llvm.mlir.constant(1073741856 : i64) : i64
    %2 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
    %3 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%2, %1) : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
    %4 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%3, %arg0) : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
    %5 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%2, %1) : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
    %6 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%5, %arg1) : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
    %7 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%0, %1) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %8 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%7, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %9 = llvm.call_intrinsic "llvm.riscv.ztt.mcolscatmax.ew"(%4, %6, %8) : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%9, %arg3) : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.ptr) -> ()
    llvm.return
  }
  llvm.func @ame_test_acquire() -> i64 {
    %0 = llvm.mlir.constant(0 : i64) : i64
    %1 = llvm.call_intrinsic "llvm.riscv.ztt.ame.acquire"(%0) : (i64) -> i64
    llvm.return %1 : i64
  }
  llvm.func @ame_test_release() {
    llvm.call_intrinsic "llvm.riscv.ztt.ame.release"() : () -> ()
    llvm.return
  }
}

