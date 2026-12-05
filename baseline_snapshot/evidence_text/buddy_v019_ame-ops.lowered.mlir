module {
  llvm.func @ame_acquire(%arg0: i64) -> i64 {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.ame.acquire"(%arg0) : (i64) -> i64
    llvm.return %0 : i64
  }
  llvm.func @ame_release() {
    llvm.call_intrinsic "llvm.riscv.ztt.ame.release"() : () -> ()
    llvm.return
  }
  llvm.func @agettyp(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>) -> i64 {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.agettyp"(%arg0) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>) -> i64
    llvm.return %0 : i64
  }
  llvm.func @asettyp(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>, %arg1: i64) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.asettyp"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>, i64) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.acc", i32, 8, 8>
  }
  llvm.func @mabs_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mabs.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mabsdiff_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mabsdiff.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mabsdiff_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mabsdiff.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @madd_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.madd.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @madd_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.madd.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mand_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mand.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mand_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mand.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mandnot_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mandnot.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mandnot_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mandnot.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcmovge_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcmovge.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcmovlt_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcmovlt.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcmpge_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcmpge.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcmpge_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcmpge.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcmplt_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcmplt.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcmplt_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcmplt.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcolbcast_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcolbcast.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcolgather_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcolgather.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcolid_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcolid.ew"(%arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcolshift_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcolshift.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcolunzip_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcolunzip.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)>
    llvm.return %0 : !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)>
  }
  llvm.func @mcolzip_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcolzip.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)>
    llvm.return %0 : !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)>
  }
  llvm.func @mconv_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mconv.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mbcast_m_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mbcast.m.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcos_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcos.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mexp2_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mexp2.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mfrintm_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mfrintm.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mfrintn_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mfrintn.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mfrintp_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mfrintp.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mfrintz_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mfrintz.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mgettyp(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> i64 {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mgettyp"(%arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> i64
    llvm.return %0 : i64
  }
  llvm.func @mhdiff_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mhdiff.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mhdiff_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mhdiff.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mldexp_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mldexp.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mldexp_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mldexp.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mldexpacc_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mldexpacc.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mldexpacc_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mldexpacc.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mlog2_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mlog2.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mlog2sub_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mlog2sub.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mlog2sub_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mlog2sub.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mls_1r(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mls.1r"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mls_cm(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mls.cm"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mls_rm(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mls.rm"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mls_st(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.ptr, %arg2: i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mls.st"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mls_tst(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.ptr, %arg2: i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mls.tst"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmax_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmax.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmax_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmax.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmean_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmean.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmean_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmean.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmin_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmin.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmin_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmin.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmov_m_a(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.acc", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmov.m.a"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.acc", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmov_a_m(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmov.a.m"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.acc", i32, 8, 8>
  }
  llvm.func @mmov_m_m(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmov.m.m"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmove8_m_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmove8.m.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmove16_m_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmove16.m.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmove32_m_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmove32.m.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmove64_m_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmove64.m.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmove8_x_m(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64) -> i64 {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmove8.x.m"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64) -> i64
    llvm.return %0 : i64
  }
  llvm.func @mmove16_x_m(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64) -> i64 {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmove16.x.m"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64) -> i64
    llvm.return %0 : i64
  }
  llvm.func @mmove32_x_m(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64) -> i64 {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmove32.x.m"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64) -> i64
    llvm.return %0 : i64
  }
  llvm.func @mmove64_x_m(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64) -> i64 {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmove64.x.m"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64) -> i64
    llvm.return %0 : i64
  }
  llvm.func @mmul_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmul.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmul_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmul.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmulacc_2d(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulacc.2d"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.acc", i32, 8, 8>
  }
  llvm.func @mmulacc_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulacc.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmulacc_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulacc.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmulaccneg_2d(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulaccneg.2d"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.acc", i32, 8, 8>
  }
  llvm.func @mmulaccneg_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulaccneg.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmulaccneg_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulaccneg.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmuladd_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmuladd.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmuladd_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmuladd.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmulatacc_2d(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulatacc.2d"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.acc", i32, 8, 8>
  }
  llvm.func @mmulataccneg_2d(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulataccneg.2d"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.acc", i32, 8, 8>
  }
  llvm.func @mmulbtacc_2d(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulbtacc.2d"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.acc", i32, 8, 8>
  }
  llvm.func @mmulbtaccneg_2d(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulbtaccneg.2d"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.acc", i32, 8, 8>
  }
  llvm.func @mmulneg_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulneg.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmulneg_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulneg.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmulsub_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulsub.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmulsub_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulsub.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mor_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mor.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mor_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mor.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mornot_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mornot.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mornot_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mornot.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mpack_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mpack.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mprefixadd_col(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mprefixadd.col"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mprefixadd_row(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mprefixadd.row"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mprefixmax_col(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mprefixmax.col"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mprefixmax_row(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mprefixmax.row"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mrdexp_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrdexp.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mrdexpacc_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrdexpacc.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mrec_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrec.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mreduceadd_col(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mreduceadd.col"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mreduceadd_row(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mreduceadd.row"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mreducemax_col(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mreducemax.col"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mreducemax_row(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mreducemax.row"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mreducemin_col(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mreducemin.col"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mreducemin_row(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mreducemin.row"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mrowbcast_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrowbcast.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mrowgather_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrowgather.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mrowid_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrowid.ew"(%arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mrowshift_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrowshift.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mrowunzip_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrowunzip.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)>
    llvm.return %0 : !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)>
  }
  llvm.func @mrowzip_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrowzip.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)>
    llvm.return %0 : !llvm.struct<(target<"riscv.ztt.matrix", i32, 8, 8>, target<"riscv.ztt.matrix", i32, 8, 8>)>
  }
  llvm.func @mrsqrt_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrsqrt.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mrowscatadd_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrowscatadd.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcolscatadd_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcolscatadd.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mrowscatmax_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mrowscatmax.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mcolscatmax_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mcolscatmax.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mselge_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mselge.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msellt_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msellt.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msettyp(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msettyp"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msin_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msin.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msll_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msll.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msll_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msll.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msqrt_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msqrt.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msra_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msra.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msra_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msra.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msrl_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msrl.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msrl_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msrl.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mss_1r(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.ptr) {
    llvm.call_intrinsic "llvm.riscv.ztt.mss.1r"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr) -> ()
    llvm.return
  }
  llvm.func @mss_cm(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.ptr) {
    llvm.call_intrinsic "llvm.riscv.ztt.mss.cm"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr) -> ()
    llvm.return
  }
  llvm.func @mss_rm(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.ptr) {
    llvm.call_intrinsic "llvm.riscv.ztt.mss.rm"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr) -> ()
    llvm.return
  }
  llvm.func @mss_st(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.ptr, %arg2: i64) {
    llvm.call_intrinsic "llvm.riscv.ztt.mss.st"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr, i64) -> ()
    llvm.return
  }
  llvm.func @mss_tst(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.ptr, %arg2: i64) {
    llvm.call_intrinsic "llvm.riscv.ztt.mss.tst"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.ptr, i64) -> ()
    llvm.return
  }
  llvm.func @msub_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msub.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msub_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msub.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msublog2_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msublog2.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @msublog2_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.msublog2.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mtanh_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mtanh.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @munpack_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.munpack.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mxor_ew(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mxor.ew"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mxor_ew_x(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: i64, %arg2: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mxor.ew.x"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, i64, !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mzero_2d_acc(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mzero.2d.acc"(%arg0) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.acc", i32, 8, 8>
  }
  llvm.func @mzero_2d_m(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mzero.2d.m"(%arg0) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mconv_mixed(%arg0: !llvm.target<"riscv.ztt.matrix", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i8, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mconv.ew"(%arg0, %arg1) : (!llvm.target<"riscv.ztt.matrix", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i8, 8, 8>) -> !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.matrix", i32, 8, 8>
  }
  llvm.func @mmulacc_mixed(%arg0: !llvm.target<"riscv.ztt.acc", i32, 8, 8>, %arg1: !llvm.target<"riscv.ztt.matrix", i8, 8, 8>, %arg2: !llvm.target<"riscv.ztt.matrix", i16, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8> {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.mmulacc.2d"(%arg0, %arg1, %arg2) : (!llvm.target<"riscv.ztt.acc", i32, 8, 8>, !llvm.target<"riscv.ztt.matrix", i8, 8, 8>, !llvm.target<"riscv.ztt.matrix", i16, 8, 8>) -> !llvm.target<"riscv.ztt.acc", i32, 8, 8>
    llvm.return %0 : !llvm.target<"riscv.ztt.acc", i32, 8, 8>
  }
  llvm.func @acquire_i8(%arg0: i8) -> i8 {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.ame.acquire"(%arg0) : (i8) -> i8
    llvm.return %0 : i8
  }
  llvm.func @acquire_i16(%arg0: i16) -> i16 {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.ame.acquire"(%arg0) : (i16) -> i16
    llvm.return %0 : i16
  }
  llvm.func @acquire_i32(%arg0: i32) -> i32 {
    %0 = llvm.call_intrinsic "llvm.riscv.ztt.ame.acquire"(%arg0) : (i32) -> i32
    llvm.return %0 : i32
  }
}

