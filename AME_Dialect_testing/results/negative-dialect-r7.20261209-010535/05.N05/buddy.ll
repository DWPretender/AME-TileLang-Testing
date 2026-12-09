; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"

define void @probe_mcolgather_ew(ptr %0, ptr %1, ptr %2, ptr %3) {
  %5 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8) undef, i64 1073741856)
  %6 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %5, ptr %0)
  %7 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8) undef, i64 1073741856)
  %8 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %7, ptr %1)
  %9 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8) undef, i64 1073741856)
  %10 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %9, ptr %2)
  %11 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolgather.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %6, target("riscv.ztt.matrix", i32, 8, 8) %8, target("riscv.ztt.matrix", i32, 8, 8) %10)
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %11, ptr %3)
  ret void
}

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolgather.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), ptr) #0

attributes #0 = { convergent nocallback nofree nounwind }

!llvm.module.flags = !{!0}

!0 = !{i32 2, !"Debug Info Version", i32 3}
