module {
  llvm.func @ame_case(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: !llvm.ptr, %arg4: !llvm.ptr, %arg5: i64, %arg6: i64) -> i64 {
    %0 = llvm.mlir.constant(0 : i64) : i64
    %1 = llvm.mlir.constant(1 : i64) : i64
    %2 = llvm.mlir.constant(1073741856 : i64) : i64
    %3 = llvm.call_intrinsic "llvm.riscv.ztt.ame.acquire"(%0) : (i64) -> i64
    %4 = llvm.and %3, %1 : i64
    %5 = llvm.icmp "ne" %4, %0 : i64
    llvm.cond_br %5, ^bb1, ^bb2
  ^bb1:  // pred: ^bb0
    llvm.inline_asm has_side_effects "csrw amestatus, zero", "~{memory}"  : () -> ()
    %6 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %7 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%6, %2) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %8 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%7, %arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %9 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %10 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%9, %2) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %11 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%10, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %12 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %13 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%12, %2) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %14 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%13, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %15 = llvm.call @ame_before(%11, %14, %arg5, %arg6) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %16 = llvm.call_intrinsic "llvm.riscv.ztt.mcolshift.ew.x"(%8, %arg6, %11) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%16, %arg3) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%15, %arg4) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    %17 = llvm.inline_asm has_side_effects "csrr $0, amestatus", "=r,~{memory}"  : () -> i64
    llvm.call_intrinsic "llvm.riscv.ztt.ame.release"() : () -> ()
    llvm.br ^bb3(%17 : i64)
  ^bb2:  // pred: ^bb0
    llvm.br ^bb3(%3 : i64)
  ^bb3(%18: i64):  // 2 preds: ^bb1, ^bb2
    llvm.br ^bb4
  ^bb4:  // pred: ^bb3
    llvm.return %18 : i64
  }
  llvm.func @ame_before(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, %arg2: i64, %arg3: i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcolshift.ew.x"(%arg1, %arg2, %arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
  }
}

