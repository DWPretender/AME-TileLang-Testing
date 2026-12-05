module {
  llvm.func @probe_mrowscatadd_ew(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: !llvm.ptr) {
    %0 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %1 = llvm.mlir.constant(540016912 : i64) : i64
    %2 = llvm.mlir.constant(1073741856 : i64) : i64
    %3 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
    %4 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%3, %1) : (!llvm.target<"riscv.ztt.matrix", bf16, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
    %5 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%4, %arg0) : (!llvm.target<"riscv.ztt.matrix", bf16, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
    %6 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%0, %2) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %7 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%6, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %8 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%3, %1) : (!llvm.target<"riscv.ztt.matrix", bf16, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
    %9 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%8, %arg2) : (!llvm.target<"riscv.ztt.matrix", bf16, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
    %10 = llvm.call_intrinsic "llvm.riscv.ztt.mrowscatadd.ew"(%5, %7, %9) : (!llvm.target<"riscv.ztt.matrix", bf16, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%10, %arg3) : (!llvm.target<"riscv.ztt.matrix", bf16, 4, 4>, !llvm.ptr) -> ()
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

