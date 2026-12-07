; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"

define void @probe_mrowunzip_ew(ptr %0, ptr %1, ptr %2, ptr %3, ptr %4, ptr %5) {
  %7 = call target("riscv.ztt.matrix", float, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_f32_4_4t.i64(target("riscv.ztt.matrix", float, 4, 4) undef, i64 540016928)
  %8 = call target("riscv.ztt.matrix", float, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4) %7, ptr %0)
  %9 = call target("riscv.ztt.matrix", float, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_f32_4_4t.i64(target("riscv.ztt.matrix", float, 4, 4) undef, i64 540016928)
  %10 = call target("riscv.ztt.matrix", float, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4) %9, ptr %1)
  %11 = call { target("riscv.ztt.matrix", float, 4, 4), target("riscv.ztt.matrix", float, 4, 4) } @llvm.riscv.ztt.mrowunzip.ew.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4) %8, target("riscv.ztt.matrix", float, 4, 4) %10)
  %12 = extractvalue { target("riscv.ztt.matrix", float, 4, 4), target("riscv.ztt.matrix", float, 4, 4) } %11, 0
  %13 = extractvalue { target("riscv.ztt.matrix", float, 4, 4), target("riscv.ztt.matrix", float, 4, 4) } %11, 1
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4) %12, ptr %2)
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4) %13, ptr %3)
  %14 = call { target("riscv.ztt.matrix", float, 4, 4), target("riscv.ztt.matrix", float, 4, 4) } @llvm.riscv.ztt.mrowzip.ew.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4) %12, target("riscv.ztt.matrix", float, 4, 4) %13)
  %15 = extractvalue { target("riscv.ztt.matrix", float, 4, 4), target("riscv.ztt.matrix", float, 4, 4) } %14, 0
  %16 = extractvalue { target("riscv.ztt.matrix", float, 4, 4), target("riscv.ztt.matrix", float, 4, 4) } %14, 1
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4) %15, ptr %4)
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4) %16, ptr %5)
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
declare target("riscv.ztt.matrix", float, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_f32_4_4t.i64(target("riscv.ztt.matrix", float, 4, 4), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", float, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare { target("riscv.ztt.matrix", float, 4, 4), target("riscv.ztt.matrix", float, 4, 4) } @llvm.riscv.ztt.mrowunzip.ew.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4), target("riscv.ztt.matrix", float, 4, 4)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare { target("riscv.ztt.matrix", float, 4, 4), target("riscv.ztt.matrix", float, 4, 4) } @llvm.riscv.ztt.mrowzip.ew.triscv.ztt.matrix_f32_4_4t(target("riscv.ztt.matrix", float, 4, 4), target("riscv.ztt.matrix", float, 4, 4)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.ame.acquire.i64(i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.ame.release() #0

attributes #0 = { convergent nocallback nofree nounwind }

!llvm.module.flags = !{!0}

!0 = !{i32 2, !"Debug Info Version", i32 3}
