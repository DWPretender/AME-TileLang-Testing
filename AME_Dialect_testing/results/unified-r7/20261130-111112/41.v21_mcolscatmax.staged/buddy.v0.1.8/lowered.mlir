module {
  llvm.func @ame_case(%arg0: !llvm.ptr, %arg1: !llvm.ptr, %arg2: !llvm.ptr, %arg3: !llvm.ptr) -> i64 {
    %0 = llvm.mlir.constant(0 : i64) : i64
    %1 = llvm.mlir.constant(1 : i64) : i64
    %2 = llvm.mlir.constant(1073741856 : i64) : i64
    %3 = llvm.mlir.constant(32 : i64) : i64
    %4 = llvm.call_intrinsic "llvm.riscv.ztt.ame.acquire"(%0) : (i64) -> i64
    %5 = llvm.and %4, %1 : i64
    %6 = llvm.icmp "ne" %5, %0 : i64
    llvm.cond_br %6, ^bb1, ^bb2
  ^bb1:  // pred: ^bb0
    llvm.inline_asm has_side_effects "csrw amestatus, zero", "~{memory}"  : () -> ()
    %7 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %8 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%7, %2) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %9 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%8, %arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %10 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %11 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%10, %2) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %12 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%11, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %13 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %14 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%13, %3) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %15 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%14, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    %16 = llvm.call_intrinsic "llvm.riscv.ztt.mcolscatmax.ew"(%9, %12, %15) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.target<"riscv.ztt.matrix", i32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%16, %arg3) : (!llvm.target<"riscv.ztt.matrix", i32, 4, 4>, !llvm.ptr) -> ()
    %17 = llvm.inline_asm has_side_effects "csrr $0, amestatus", "=r,~{memory}"  : () -> i64
    llvm.call_intrinsic "llvm.riscv.ztt.ame.release"() : () -> ()
    llvm.br ^bb3(%17 : i64)
  ^bb2:  // pred: ^bb0
    llvm.br ^bb3(%4 : i64)
  ^bb3(%18: i64):  // 2 preds: ^bb1, ^bb2
    llvm.br ^bb4
  ^bb4:  // pred: ^bb3
    llvm.return %18 : i64
  }
}

