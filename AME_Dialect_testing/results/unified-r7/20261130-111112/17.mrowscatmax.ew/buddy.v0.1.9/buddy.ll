; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"

define i64 @ame_case(ptr %0, ptr %1, ptr %2, ptr %3) {
  %5 = call i64 @llvm.riscv.ztt.ame.acquire.i64(i64 0)
  %6 = and i64 %5, 1
  %7 = icmp ne i64 %6, 0
  br i1 %7, label %8, label %17

8:                                                ; preds = %4
  call void asm sideeffect "csrw amestatus, zero", "~{memory}"()
  %9 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) undef, i64 1073741856)
  %10 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %9, ptr %0)
  %11 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) undef, i64 1073741856)
  %12 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %11, ptr %1)
  %13 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) undef, i64 1073741856)
  %14 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %13, ptr %2)
  %15 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mrowscatmax.ew.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %10, target("riscv.ztt.matrix", i32, 4, 4) %12, target("riscv.ztt.matrix", i32, 4, 4) %14)
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %15, ptr %3)
  %16 = call i64 asm sideeffect "csrr $0, amestatus", "=r,~{memory}"()
  call void @llvm.riscv.ztt.ame.release()
  br label %18

17:                                               ; preds = %4
  br label %18

18:                                               ; preds = %8, %17
  %19 = phi i64 [ %5, %17 ], [ %16, %8 ]
  br label %20

20:                                               ; preds = %18
  ret i64 %19
}

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.ame.acquire.i64(i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mrowscatmax.ew.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.ame.release() #0

attributes #0 = { convergent nocallback nofree nounwind }

!llvm.module.flags = !{!0}

!0 = !{i32 2, !"Debug Info Version", i32 3}
