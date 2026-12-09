; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"

define i64 @ame_case(ptr %0, ptr %1, ptr %2, ptr %3, ptr %4, i64 %5, i64 %6) {
  %8 = call i64 @llvm.riscv.ztt.ame.acquire.i64(i64 0)
  %9 = and i64 %8, 1
  %10 = icmp ne i64 %9, 0
  br i1 %10, label %11, label %21

11:                                               ; preds = %7
  call void asm sideeffect "csrw amestatus, zero", "~{memory}"()
  %12 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) undef, i64 1073741856)
  %13 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %12, ptr %0)
  %14 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) undef, i64 1073741856)
  %15 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %14, ptr %1)
  %16 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) undef, i64 1073741856)
  %17 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %16, ptr %2)
  %18 = call target("riscv.ztt.matrix", i32, 4, 4) @ame_before(target("riscv.ztt.matrix", i32, 4, 4) %15, target("riscv.ztt.matrix", i32, 4, 4) %17, i64 %5, i64 %6)
  %19 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mrowshift.ew.x.triscv.ztt.matrix_i32_4_4t.i64.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %13, i64 %6, target("riscv.ztt.matrix", i32, 4, 4) %15)
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %19, ptr %3)
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %18, ptr %4)
  %20 = call i64 asm sideeffect "csrr $0, amestatus", "=r,~{memory}"()
  call void @llvm.riscv.ztt.ame.release()
  br label %22

21:                                               ; preds = %7
  br label %22

22:                                               ; preds = %11, %21
  %23 = phi i64 [ %8, %21 ], [ %20, %11 ]
  br label %24

24:                                               ; preds = %22
  ret i64 %23
}

define target("riscv.ztt.matrix", i32, 4, 4) @ame_before(target("riscv.ztt.matrix", i32, 4, 4) %0, target("riscv.ztt.matrix", i32, 4, 4) %1, i64 %2, i64 %3) {
  %5 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mrowshift.ew.x.triscv.ztt.matrix_i32_4_4t.i64.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %1, i64 %2, target("riscv.ztt.matrix", i32, 4, 4) %0)
  ret target("riscv.ztt.matrix", i32, 4, 4) %5
}

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.ame.acquire.i64(i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mrowshift.ew.x.triscv.ztt.matrix_i32_4_4t.i64.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), i64, target("riscv.ztt.matrix", i32, 4, 4)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.ame.release() #0

attributes #0 = { convergent nocallback nofree nounwind }

!llvm.module.flags = !{!0}

!0 = !{i32 2, !"Debug Info Version", i32 3}
