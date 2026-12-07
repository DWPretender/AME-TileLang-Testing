; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"

define void @probe(ptr %0) {
  %2 = call target("riscv.ztt.matrix", i64, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i64_4_4t.i64(target("riscv.ztt.matrix", i64, 4, 4) undef, i64 1073741856)
  %3 = call target("riscv.ztt.matrix", i64, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i64_4_4t(target("riscv.ztt.matrix", i64, 4, 4) %2, ptr %0)
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i64_4_4t(target("riscv.ztt.matrix", i64, 4, 4) %3, ptr %0)
  ret void
}

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i64, 4, 4) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i64_4_4t.i64(target("riscv.ztt.matrix", i64, 4, 4), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i64, 4, 4) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i64_4_4t(target("riscv.ztt.matrix", i64, 4, 4), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i64_4_4t(target("riscv.ztt.matrix", i64, 4, 4), ptr) #0

attributes #0 = { convergent nocallback nofree nounwind }

!llvm.module.flags = !{!0}

!0 = !{i32 2, !"Debug Info Version", i32 3}
