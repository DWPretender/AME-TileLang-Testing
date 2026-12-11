!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
!pair = !llvm.struct<(!m, !m)>

module {
  func.func @probe_r7_combo_02_mcolzip_only(
      %in0_ptr: !llvm.ptr,
      %in1_ptr: !llvm.ptr,
      %out0_ptr: !llvm.ptr,
      %out1_ptr: !llvm.ptr
  ) {
    %signed_i32 = arith.constant 1073741856 : i64

    // Load input matrix A.
    %a_undef = llvm.mlir.undef : !m
    %a_typed = ame.msettyp %a_undef, %signed_i32 : (!m, i64) -> !m
    %a = ame.mls.rm %a_typed, %in0_ptr : (!m, !llvm.ptr) -> !m

    // Load input matrix B.
    %b_undef = llvm.mlir.undef : !m
    %b_typed = ame.msettyp %b_undef, %signed_i32 : (!m, i64) -> !m
    %b = ame.mls.rm %b_typed, %in1_ptr : (!m, !llvm.ptr) -> !m

    // Execute exactly one target instruction.
    %zip_pair = ame.mcolzip.ew %a, %b : (!m, !m) -> !pair

    // Extract both outputs.
    %zip0 = llvm.extractvalue %zip_pair[0] : !pair
    %zip1 = llvm.extractvalue %zip_pair[1] : !pair

    // Store both intermediate matrices directly.
    ame.mss.rm %zip0, %out0_ptr : (!m, !llvm.ptr) -> ()
    ame.mss.rm %zip1, %out1_ptr : (!m, !llvm.ptr) -> ()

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
