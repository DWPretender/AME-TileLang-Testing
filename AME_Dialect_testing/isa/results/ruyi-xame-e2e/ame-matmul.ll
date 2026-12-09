; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"

define void @ame_matmul(target("riscv.ztt.matrix", i32, 4, 4) %0, target("riscv.ztt.matrix", i32, 4, 4) %1, target("riscv.ztt.matrix", i32, 4, 4) %2, target("riscv.ztt.acc", i32, 4, 4) %3, i64 %4, i64 %5, ptr %6, ptr %7, ptr %8) {
  %10 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) %0, i64 %4)
  %11 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) %1, i64 %4)
  %12 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) %2, i64 %4)
  %13 = call target("riscv.ztt.acc", i32, 4, 4) @llvm.riscv.ztt.asettyp.triscv.ztt.acc_i32_4_4t.i64(target("riscv.ztt.acc", i32, 4, 4) %3, i64 %5)
  %14 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %10, ptr %6)
  %15 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %11, ptr %7)
  %16 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %12, ptr %8)
  %17 = call target("riscv.ztt.acc", i32, 4, 4) @llvm.riscv.ztt.mmov.a.m.triscv.ztt.acc_i32_4_4t.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.acc", i32, 4, 4) %13, target("riscv.ztt.matrix", i32, 4, 4) %16)
  %18 = call target("riscv.ztt.acc", i32, 4, 4) @llvm.riscv.ztt.mmulacc.2d.triscv.ztt.acc_i32_4_4t.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.acc", i32, 4, 4) %17, target("riscv.ztt.matrix", i32, 4, 4) %14, target("riscv.ztt.matrix", i32, 4, 4) %15)
  %19 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mmov.m.a.triscv.ztt.matrix_i32_4_4t.triscv.ztt.acc_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %16, target("riscv.ztt.acc", i32, 4, 4) %18)
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %19, ptr %8)
  ret void
}

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 4, 4) @llvm.riscv.ztt.asettyp.triscv.ztt.acc_i32_4_4t.i64(target("riscv.ztt.acc", i32, 4, 4), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 4, 4) @llvm.riscv.ztt.mmov.a.m.triscv.ztt.acc_i32_4_4t.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.acc", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 4, 4) @llvm.riscv.ztt.mmulacc.2d.triscv.ztt.acc_i32_4_4t.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.acc", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mmov.m.a.triscv.ztt.matrix_i32_4_4t.triscv.ztt.acc_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.acc", i32, 4, 4)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), ptr) #0

attributes #0 = { convergent nocallback nofree nounwind }

!llvm.module.flags = !{!0}

!0 = !{i32 2, !"Debug Info Version", i32 3}
