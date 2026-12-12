!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
!pair = !llvm.struct<(!m, !m)>

module {
  func.func @probe_r7_combo_auto_l4_0326(%in0_ptr: !llvm.ptr, %in1_ptr: !llvm.ptr, %out0_ptr: !llvm.ptr, %out1_ptr: !llvm.ptr) {
    %signed_i32 = arith.constant 1073741856 : i64
    %a_undef = llvm.mlir.undef : !m
    %a_typed = ame.msettyp %a_undef, %signed_i32 : (!m, i64) -> !m
    %a = ame.mls.rm %a_typed, %in0_ptr : (!m, !llvm.ptr) -> !m
    %b_undef = llvm.mlir.undef : !m
    %b_typed = ame.msettyp %b_undef, %signed_i32 : (!m, i64) -> !m
    %b = ame.mls.rm %b_typed, %in1_ptr : (!m, !llvm.ptr) -> !m
    %pair_0 = ame.mrowunzip.ew %a, %b : (!m, !m) -> !pair
    %left_0 = llvm.extractvalue %pair_0[0] : !pair
    %right_0 = llvm.extractvalue %pair_0[1] : !pair
    %pair_1 = ame.mrowunzip.ew %left_0, %right_0 : (!m, !m) -> !pair
    %left_1 = llvm.extractvalue %pair_1[0] : !pair
    %right_1 = llvm.extractvalue %pair_1[1] : !pair
    %pair_2 = ame.mcolunzip.ew %left_1, %right_1 : (!m, !m) -> !pair
    %left_2 = llvm.extractvalue %pair_2[0] : !pair
    %right_2 = llvm.extractvalue %pair_2[1] : !pair
    %pair_3 = ame.mcolunzip.ew %left_2, %right_2 : (!m, !m) -> !pair
    %left_3 = llvm.extractvalue %pair_3[0] : !pair
    %right_3 = llvm.extractvalue %pair_3[1] : !pair
    ame.mss.rm %left_3, %out0_ptr : (!m, !llvm.ptr) -> ()
    ame.mss.rm %right_3, %out1_ptr : (!m, !llvm.ptr) -> ()
    return
  }
}
