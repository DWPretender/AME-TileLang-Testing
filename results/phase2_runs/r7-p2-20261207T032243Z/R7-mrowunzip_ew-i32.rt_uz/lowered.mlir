module {
  llvm.func @probe_mrowunzip_ew(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: !llvm.ptr, %arg4: !llvm.ptr, %arg5: !llvm.ptr) {
    %0 = llvm.mlir.constant(1073741856 : i64) : i64
    %1 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %2 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%1, %0) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %3 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%2, %arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %4 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%1, %0) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %5 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%4, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %6 = llvm.call_intrinsic "llvm.riscv.ztt.mrowunzip.ew"(%3, %5) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)>
    %7 = llvm.extractvalue %6[0] : !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)> 
    %8 = llvm.extractvalue %6[1] : !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)> 
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%7, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%8, %arg3) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    %9 = llvm.call_intrinsic "llvm.riscv.ztt.mrowzip.ew"(%7, %8) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)>
    %10 = llvm.extractvalue %9[0] : !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)> 
    %11 = llvm.extractvalue %9[1] : !llvm.struct<(target<"riscv.ztt.matrix", i32, 4, 4>, target<"riscv.ztt.matrix", i32, 4, 4>)> 
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%10, %arg4) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%11, %arg5) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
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

