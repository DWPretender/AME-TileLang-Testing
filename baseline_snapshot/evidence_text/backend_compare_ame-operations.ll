; ModuleID = 'LLVMDialectModule'
source_filename = "LLVMDialectModule"

define i64 @ame_acquire(i64 %0) {
  %2 = call i64 @llvm.riscv.ztt.ame.acquire.i64(i64 %0)
  ret i64 %2
}

define void @ame_release() {
  call void @llvm.riscv.ztt.ame.release()
  ret void
}

define i64 @agettyp(target("riscv.ztt.acc", i32, 8, 8) %0) {
  %2 = call i64 @llvm.riscv.ztt.agettyp.i64.triscv.ztt.acc_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8) %0)
  ret i64 %2
}

define target("riscv.ztt.acc", i32, 8, 8) @asettyp(target("riscv.ztt.acc", i32, 8, 8) %0, i64 %1) {
  %3 = call target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.asettyp.triscv.ztt.acc_i32_8_8t.i64(target("riscv.ztt.acc", i32, 8, 8) %0, i64 %1)
  ret target("riscv.ztt.acc", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mabs_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mabs.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mabsdiff_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mabsdiff.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mabsdiff_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mabsdiff.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @madd_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.madd.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @madd_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.madd.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mand_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mand.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mand_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mand.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mandnot_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mandnot.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mandnot_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mandnot.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcmovge_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmovge.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcmovlt_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmovlt.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcmpge_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmpge.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcmpge_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmpge.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcmplt_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmplt.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcmplt_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmplt.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcolbcast_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolbcast.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcolgather_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolgather.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcolid_ew(target("riscv.ztt.matrix", i32, 8, 8) %0) {
  %2 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolid.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0)
  ret target("riscv.ztt.matrix", i32, 8, 8) %2
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcolshift_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolshift.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @mcolunzip_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @llvm.riscv.ztt.mcolunzip.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } %3
}

define { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @mcolzip_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @llvm.riscv.ztt.mcolzip.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mconv_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mconv.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mbcast_m_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, i64 %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mbcast.m.x.triscv.ztt.matrix_i32_8_8t.i64.i64(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, i64 %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcos_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcos.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mexp2_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mexp2.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mfrintm_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mfrintm.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mfrintn_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mfrintn.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mfrintp_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mfrintp.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mfrintz_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mfrintz.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define i64 @mgettyp(target("riscv.ztt.matrix", i32, 8, 8) %0) {
  %2 = call i64 @llvm.riscv.ztt.mgettyp.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0)
  ret i64 %2
}

define target("riscv.ztt.matrix", i32, 8, 8) @mhdiff_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mhdiff.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mhdiff_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mhdiff.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mldexp_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mldexp.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mldexp_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mldexp.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mldexpacc_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mldexpacc.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mldexpacc_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mldexpacc.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mlog2_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mlog2.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mlog2sub_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mlog2sub.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mlog2sub_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mlog2sub.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mls_1r(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.1r.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mls_cm(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.cm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mls_rm(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mls_st(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1, i64 %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.st.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1, i64 %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mls_tst(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1, i64 %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.tst.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1, i64 %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmax_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmax.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmax_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmax.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmean_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmean.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmean_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmean.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmin_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmin.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmin_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmin.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmov_m_a(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.acc", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmov.m.a.triscv.ztt.matrix_i32_8_8t.triscv.ztt.acc_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.acc", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.acc", i32, 8, 8) @mmov_a_m(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmov.a.m.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.acc", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmov_m_m(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmov.m.m.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmove8_m_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, i64 %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmove8.m.x.triscv.ztt.matrix_i32_8_8t.i64.i64(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, i64 %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmove16_m_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, i64 %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmove16.m.x.triscv.ztt.matrix_i32_8_8t.i64.i64(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, i64 %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmove32_m_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, i64 %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmove32.m.x.triscv.ztt.matrix_i32_8_8t.i64.i64(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, i64 %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmove64_m_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, i64 %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmove64.m.x.triscv.ztt.matrix_i32_8_8t.i64.i64(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, i64 %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define i64 @mmove8_x_m(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1) {
  %3 = call i64 @llvm.riscv.ztt.mmove8.x.m.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1)
  ret i64 %3
}

define i64 @mmove16_x_m(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1) {
  %3 = call i64 @llvm.riscv.ztt.mmove16.x.m.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1)
  ret i64 %3
}

define i64 @mmove32_x_m(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1) {
  %3 = call i64 @llvm.riscv.ztt.mmove32.x.m.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1)
  ret i64 %3
}

define i64 @mmove64_x_m(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1) {
  %3 = call i64 @llvm.riscv.ztt.mmove64.x.m.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1)
  ret i64 %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmul_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmul.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmul_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmul.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.acc", i32, 8, 8) @mmulacc_2d(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulacc.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.acc", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmulacc_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulacc.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmulacc_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulacc.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.acc", i32, 8, 8) @mmulaccneg_2d(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulaccneg.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.acc", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmulaccneg_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulaccneg.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmulaccneg_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulaccneg.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmuladd_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmuladd.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmuladd_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmuladd.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.acc", i32, 8, 8) @mmulatacc_2d(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulatacc.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.acc", i32, 8, 8) %4
}

define target("riscv.ztt.acc", i32, 8, 8) @mmulataccneg_2d(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulataccneg.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.acc", i32, 8, 8) %4
}

define target("riscv.ztt.acc", i32, 8, 8) @mmulbtacc_2d(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulbtacc.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.acc", i32, 8, 8) %4
}

define target("riscv.ztt.acc", i32, 8, 8) @mmulbtaccneg_2d(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulbtaccneg.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.acc", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmulneg_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulneg.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmulneg_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulneg.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmulsub_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulsub.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mmulsub_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulsub.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mor_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mor.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mor_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mor.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mornot_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mornot.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mornot_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mornot.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mpack_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mpack.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mprefixadd_col(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mprefixadd.col.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mprefixadd_row(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mprefixadd.row.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mprefixmax_col(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mprefixmax.col.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mprefixmax_row(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mprefixmax.row.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mrdexp_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrdexp.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mrdexpacc_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrdexpacc.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mrec_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrec.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mreduceadd_col(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreduceadd.col.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mreduceadd_row(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreduceadd.row.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mreducemax_col(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreducemax.col.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mreducemax_row(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreducemax.row.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mreducemin_col(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreducemin.col.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mreducemin_row(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreducemin.row.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mrowbcast_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowbcast.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mrowgather_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowgather.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mrowid_ew(target("riscv.ztt.matrix", i32, 8, 8) %0) {
  %2 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowid.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0)
  ret target("riscv.ztt.matrix", i32, 8, 8) %2
}

define target("riscv.ztt.matrix", i32, 8, 8) @mrowshift_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowshift.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @mrowunzip_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @llvm.riscv.ztt.mrowunzip.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } %3
}

define { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @mrowzip_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @llvm.riscv.ztt.mrowzip.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mrsqrt_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrsqrt.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @mrowscatadd_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowscatadd.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcolscatadd_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolscatadd.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mrowscatmax_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowscatmax.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mcolscatmax_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolscatmax.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mselge_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mselge.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @msellt_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msellt.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @msettyp(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @msin_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msin.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @msll_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msll.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @msll_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msll.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @msqrt_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msqrt.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @msra_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msra.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @msra_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msra.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @msrl_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msrl.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @msrl_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msrl.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define void @mss_1r(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1) {
  call void @llvm.riscv.ztt.mss.1r.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1)
  ret void
}

define void @mss_cm(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1) {
  call void @llvm.riscv.ztt.mss.cm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1)
  ret void
}

define void @mss_rm(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1) {
  call void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1)
  ret void
}

define void @mss_st(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1, i64 %2) {
  call void @llvm.riscv.ztt.mss.st.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1, i64 %2)
  ret void
}

define void @mss_tst(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1, i64 %2) {
  call void @llvm.riscv.ztt.mss.tst.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8) %0, ptr %1, i64 %2)
  ret void
}

define target("riscv.ztt.matrix", i32, 8, 8) @msub_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msub.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @msub_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msub.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @msublog2_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msublog2.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @msublog2_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msublog2.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mtanh_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mtanh.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.matrix", i32, 8, 8) @munpack_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.munpack.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mxor_ew(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mxor.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i32, 8, 8) %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.matrix", i32, 8, 8) @mxor_ew_x(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2) {
  %4 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mxor.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, i64 %1, target("riscv.ztt.matrix", i32, 8, 8) %2)
  ret target("riscv.ztt.matrix", i32, 8, 8) %4
}

define target("riscv.ztt.acc", i32, 8, 8) @mzero_2d_acc(target("riscv.ztt.acc", i32, 8, 8) %0) {
  %2 = call target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mzero.2d.acc.triscv.ztt.acc_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8) %0)
  ret target("riscv.ztt.acc", i32, 8, 8) %2
}

define target("riscv.ztt.matrix", i32, 8, 8) @mzero_2d_m(target("riscv.ztt.matrix", i32, 8, 8) %0) {
  %2 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mzero.2d.m.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0)
  ret target("riscv.ztt.matrix", i32, 8, 8) %2
}

define target("riscv.ztt.matrix", i32, 8, 8) @mconv_mixed(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i8, 8, 8) %1) {
  %3 = call target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mconv.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i8_8_8t(target("riscv.ztt.matrix", i32, 8, 8) %0, target("riscv.ztt.matrix", i8, 8, 8) %1)
  ret target("riscv.ztt.matrix", i32, 8, 8) %3
}

define target("riscv.ztt.acc", i32, 8, 8) @mmulacc_mixed(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i8, 8, 8) %1, target("riscv.ztt.matrix", i16, 8, 8) %2) {
  %4 = call target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulacc.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i8_8_8t.triscv.ztt.matrix_i16_8_8t(target("riscv.ztt.acc", i32, 8, 8) %0, target("riscv.ztt.matrix", i8, 8, 8) %1, target("riscv.ztt.matrix", i16, 8, 8) %2)
  ret target("riscv.ztt.acc", i32, 8, 8) %4
}

define i8 @acquire_i8(i8 %0) {
  %2 = call i8 @llvm.riscv.ztt.ame.acquire.i8(i8 %0)
  ret i8 %2
}

define i16 @acquire_i16(i16 %0) {
  %2 = call i16 @llvm.riscv.ztt.ame.acquire.i16(i16 %0)
  ret i16 %2
}

define i32 @acquire_i32(i32 %0) {
  %2 = call i32 @llvm.riscv.ztt.ame.acquire.i32(i32 %0)
  ret i32 %2
}

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.ame.acquire.i64(i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.ame.release() #0

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.agettyp.i64.triscv.ztt.acc_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.asettyp.triscv.ztt.acc_i32_8_8t.i64(target("riscv.ztt.acc", i32, 8, 8), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mabs.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mabsdiff.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mabsdiff.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.madd.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.madd.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mand.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mand.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mandnot.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mandnot.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmovge.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmovlt.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmpge.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmpge.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmplt.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcmplt.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolbcast.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolgather.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolid.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolshift.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @llvm.riscv.ztt.mcolunzip.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @llvm.riscv.ztt.mcolzip.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mconv.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mbcast.m.x.triscv.ztt.matrix_i32_8_8t.i64.i64(target("riscv.ztt.matrix", i32, 8, 8), i64, i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcos.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mexp2.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mfrintm.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mfrintn.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mfrintp.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mfrintz.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.mgettyp.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mhdiff.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mhdiff.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mldexp.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mldexp.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mldexpacc.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mldexpacc.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mlog2.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mlog2sub.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mlog2sub.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.1r.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.cm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.rm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.st.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8), ptr, i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mls.tst.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8), ptr, i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmax.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmax.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmean.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmean.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmin.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmin.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmov.m.a.triscv.ztt.matrix_i32_8_8t.triscv.ztt.acc_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.acc", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmov.a.m.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmov.m.m.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmove8.m.x.triscv.ztt.matrix_i32_8_8t.i64.i64(target("riscv.ztt.matrix", i32, 8, 8), i64, i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmove16.m.x.triscv.ztt.matrix_i32_8_8t.i64.i64(target("riscv.ztt.matrix", i32, 8, 8), i64, i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmove32.m.x.triscv.ztt.matrix_i32_8_8t.i64.i64(target("riscv.ztt.matrix", i32, 8, 8), i64, i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmove64.m.x.triscv.ztt.matrix_i32_8_8t.i64.i64(target("riscv.ztt.matrix", i32, 8, 8), i64, i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.mmove8.x.m.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.mmove16.x.m.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.mmove32.x.m.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare i64 @llvm.riscv.ztt.mmove64.x.m.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmul.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmul.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulacc.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulacc.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulacc.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulaccneg.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulaccneg.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulaccneg.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmuladd.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmuladd.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulatacc.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulataccneg.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulbtacc.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulbtaccneg.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulneg.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulneg.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulsub.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mmulsub.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mor.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mor.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mornot.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mornot.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mpack.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mprefixadd.col.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mprefixadd.row.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mprefixmax.col.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mprefixmax.row.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrdexp.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrdexpacc.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrec.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreduceadd.col.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreduceadd.row.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreducemax.col.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreducemax.row.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreducemin.col.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mreducemin.row.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowbcast.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowgather.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowid.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowshift.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @llvm.riscv.ztt.mrowunzip.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare { target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8) } @llvm.riscv.ztt.mrowzip.ew.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrsqrt.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowscatadd.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolscatadd.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mrowscatmax.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mcolscatmax.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mselge.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msellt.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msettyp.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8), i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msin.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msll.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msll.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msqrt.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msra.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msra.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msrl.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msrl.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.1r.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.cm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.rm.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), ptr) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.st.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8), ptr, i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare void @llvm.riscv.ztt.mss.tst.triscv.ztt.matrix_i32_8_8t.i64(target("riscv.ztt.matrix", i32, 8, 8), ptr, i64) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msub.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msub.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msublog2.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.msublog2.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mtanh.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.munpack.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mxor.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mxor.ew.x.triscv.ztt.matrix_i32_8_8t.i64.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8), i64, target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mzero.2d.acc.triscv.ztt.acc_i32_8_8t(target("riscv.ztt.acc", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mzero.2d.m.triscv.ztt.matrix_i32_8_8t(target("riscv.ztt.matrix", i32, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.matrix", i32, 8, 8) @llvm.riscv.ztt.mconv.ew.triscv.ztt.matrix_i32_8_8t.triscv.ztt.matrix_i8_8_8t(target("riscv.ztt.matrix", i32, 8, 8), target("riscv.ztt.matrix", i8, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare target("riscv.ztt.acc", i32, 8, 8) @llvm.riscv.ztt.mmulacc.2d.triscv.ztt.acc_i32_8_8t.triscv.ztt.matrix_i8_8_8t.triscv.ztt.matrix_i16_8_8t(target("riscv.ztt.acc", i32, 8, 8), target("riscv.ztt.matrix", i8, 8, 8), target("riscv.ztt.matrix", i16, 8, 8)) #0

; Function Attrs: convergent nocallback nofree nounwind
declare i8 @llvm.riscv.ztt.ame.acquire.i8(i8) #0

; Function Attrs: convergent nocallback nofree nounwind
declare i16 @llvm.riscv.ztt.ame.acquire.i16(i16) #0

; Function Attrs: convergent nocallback nofree nounwind
declare i32 @llvm.riscv.ztt.ame.acquire.i32(i32) #0

attributes #0 = { convergent nocallback nofree nounwind }

!llvm.module.flags = !{!0}

!0 = !{i32 2, !"Debug Info Version", i32 3}
