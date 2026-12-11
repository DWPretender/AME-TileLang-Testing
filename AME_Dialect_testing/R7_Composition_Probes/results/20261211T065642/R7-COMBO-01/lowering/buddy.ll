; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"

define void @probe_r7_combo_01(ptr %0, ptr %1, ptr %2, ptr %3) {
  %5 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) undef, i64 1073741856)
  %6 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %5, ptr %0)
  %7 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) undef, i64 1073741856)
  %8 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %7, ptr %1)
  %9 = call { target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4) } @llvm.riscv.ztt.mcolzip.ew.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %6, target("riscv.ztt.matrix", i32, 4, 4) %8)
  %10 = extractvalue { target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4) } %9, 0
  %11 = extractvalue { target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4) } %9, 1
  %12 = call { target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4) } @llvm.riscv.ztt.mcolunzip.ew.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %10, target("riscv.ztt.matrix", i32, 4, 4) %11)
  %13 = extractvalue { target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4) } %12, 0
  %14 = extractvalue { target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4) } %12, 1
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %13, ptr %2)
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %14, ptr %3)
  ret void
}

define i64 @ame_test_acquire() {
  %1 = call i64 @llvm.riscv.ztt.ame.acquire.i64(i64 0)
  ret i64 %1
}

define void @ame_test_release() {
  call void @llvm.riscv.ztt.ame.release()
  ret void
}

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare { target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4) } @llvm.riscv.ztt.mcolzip.ew.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare { target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4) } @llvm.riscv.ztt.mcolunzip.ew.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.ame.acquire.i64(i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.ame.release() #0

attributes #0 = { convergent nocallback nofree nounwind }

!llvm.module.flags = !{!0}

!0 = !{i32 2, !"Debug Info Version", i32 3}
