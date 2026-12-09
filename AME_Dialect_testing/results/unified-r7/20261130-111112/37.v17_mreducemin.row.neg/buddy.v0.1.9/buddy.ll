; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"

define i64 @ame_case(ptr %0, ptr %1, ptr %2) {
  %4 = call i64 @llvm.riscv.ztt.ame.acquire.i64(i64 0)
  %5 = and i64 %4, 1
  %6 = icmp ne i64 %5, 0
  br i1 %6, label %7, label %14

7:                                                ; preds = %3
  call void asm sideeffect "csrw amestatus, zero", "~{memory}"()
  %8 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) undef, i64 1073741856)
  %9 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %8, ptr %0)
  %10 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4) undef, i64 1073741856)
  %11 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %10, ptr %1)
  %12 = call target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mreducemin.row.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %9, target("riscv.ztt.matrix", i32, 4, 4) %11)
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4) %12, ptr %2)
  %13 = call i64 asm sideeffect "csrr $0, amestatus", "=r,~{memory}"()
  call void @llvm.riscv.ztt.ame.release()
  br label %15

14:                                               ; preds = %3
  br label %15

15:                                               ; preds = %7, %14
  %16 = phi i64 [ %4, %14 ], [ %13, %7 ]
  br label %17

17:                                               ; preds = %15
  ret i64 %16
}

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.ame.acquire.i64(i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_4_4t.i64(target("riscv.ztt.matrix", i32, 4, 4), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 4, 4) @llvm.riscv.ztt.mreducemin.row.triscv.ztt.matrix_i32_4_4t.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), target("riscv.ztt.matrix", i32, 4, 4)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_4_4t(target("riscv.ztt.matrix", i32, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.ame.release() #0

attributes #0 = { convergent nocallback nofree nounwind }

!llvm.module.flags = !{!0}

!0 = !{i32 2, !"Debug Info Version", i32 3}
