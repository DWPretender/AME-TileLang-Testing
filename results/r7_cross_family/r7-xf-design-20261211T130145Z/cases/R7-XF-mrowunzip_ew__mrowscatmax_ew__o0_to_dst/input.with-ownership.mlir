// R7-XF-mrowunzip_ew__mrowscatmax_ew__o0_to_dst
// Generated type-safe two-instruction cross-family composition.
// SSA bindings: [{"from_step": 0, "input": "dst", "output": 0, "to_step": 1}]
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
!pair = !llvm.struct<(!m, !m)>

module {
  func.func @probe_r7_xf_mrowunzip_ew_mrowscatmax_ew_o0_to_dst(
      %s0_dst0_ptr: !llvm.ptr,
      %s0_dst1_ptr: !llvm.ptr,
      %s1_values_ptr: !llvm.ptr,
      %s1_indices_ptr: !llvm.ptr,
      %out_s0_0_ptr: !llvm.ptr,
      %out_s0_1_ptr: !llvm.ptr,
      %out_s1_0_ptr: !llvm.ptr
  ) {
    %desc = arith.constant 1073741856 : i64  // Int32 0x40000020
    %s0_dst0_u = llvm.mlir.undef : !m
    %s0_dst0_t = ame.msettyp %s0_dst0_u, %desc : (!m, i64) -> !m
    %s0_dst0 = ame.mls.rm %s0_dst0_t, %s0_dst0_ptr : (!m, !llvm.ptr) -> !m
    %s0_dst1_u = llvm.mlir.undef : !m
    %s0_dst1_t = ame.msettyp %s0_dst1_u, %desc : (!m, i64) -> !m
    %s0_dst1 = ame.mls.rm %s0_dst1_t, %s0_dst1_ptr : (!m, !llvm.ptr) -> !m
    %s1_values_u = llvm.mlir.undef : !m
    %s1_values_t = ame.msettyp %s1_values_u, %desc : (!m, i64) -> !m
    %s1_values = ame.mls.rm %s1_values_t, %s1_values_ptr : (!m, !llvm.ptr) -> !m
    %s1_indices_u = llvm.mlir.undef : !m
    %s1_indices_t = ame.msettyp %s1_indices_u, %desc : (!m, i64) -> !m
    %s1_indices = ame.mls.rm %s1_indices_t, %s1_indices_ptr : (!m, !llvm.ptr) -> !m
    %pair_s0 = ame.mrowunzip.ew %s0_dst0, %s0_dst1 : (!m, !m) -> !pair
    %result_s0_0 = llvm.extractvalue %pair_s0[0] : !pair
    ame.mss.rm %result_s0_0, %out_s0_0_ptr : (!m, !llvm.ptr) -> ()
    %result_s0_1 = llvm.extractvalue %pair_s0[1] : !pair
    ame.mss.rm %result_s0_1, %out_s0_1_ptr : (!m, !llvm.ptr) -> ()
    %result_s1_0 = ame.mrowscatmax.ew %result_s0_0, %s1_values, %s1_indices : (!m, !m, !m) -> !m
    ame.mss.rm %result_s1_0, %out_s1_0_ptr : (!m, !llvm.ptr) -> ()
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
