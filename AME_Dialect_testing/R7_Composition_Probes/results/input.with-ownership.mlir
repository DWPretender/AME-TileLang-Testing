!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
!pair = !llvm.struct<(!m, !m)>

module {
  func.func @probe_r7_combo_01(
      %in0_ptr: !llvm.ptr,
      %in1_ptr: !llvm.ptr,
      %out0_ptr: !llvm.ptr,
      %out1_ptr: !llvm.ptr
  ) {
    %signed_i32 = arith.constant 1073741856 : i64

    // Load original matrix A.
    %a_undef = llvm.mlir.undef : !m
    %a_typed = ame.msettyp %a_undef, %signed_i32 : (!m, i64) -> !m
    %a = ame.mls.rm %a_typed, %in0_ptr : (!m, !llvm.ptr) -> !m

    // Load original matrix B.
    %b_undef = llvm.mlir.undef : !m
    %b_typed = ame.msettyp %b_undef, %signed_i32 : (!m, i64) -> !m
    %b = ame.mls.rm %b_typed, %in1_ptr : (!m, !llvm.ptr) -> !m

    // First AME instruction: column-wise zip.
    %zip_pair = ame.mcolzip.ew %a, %b : (!m, !m) -> !pair
    %zip0 = llvm.extractvalue %zip_pair[0] : !pair
    %zip1 = llvm.extractvalue %zip_pair[1] : !pair

    // Second AME instruction: consume the actual SSA results of zip.
    %unzip_pair = ame.mcolunzip.ew %zip0, %zip1 : (!m, !m) -> !pair
    %final_a = llvm.extractvalue %unzip_pair[0] : !pair
    %final_b = llvm.extractvalue %unzip_pair[1] : !pair

    // Store final results.
    ame.mss.rm %final_a, %out0_ptr : (!m, !llvm.ptr) -> ()
    ame.mss.rm %final_b, %out1_ptr : (!m, !llvm.ptr) -> ()

    return
  }

  func.func @ame_test_acquire() -> i64 {
    %zero = arith.constant 0 : i64
    %owner = ame.acquire %zero : (i64) -> i64
    return %owner : i64
  }

  func.func @ame_test_release() {
    ame.release : () -> ()
    return
  }

}
