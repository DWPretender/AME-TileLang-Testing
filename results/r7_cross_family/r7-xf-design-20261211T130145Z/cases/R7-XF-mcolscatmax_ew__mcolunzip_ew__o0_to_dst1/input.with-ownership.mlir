// R7-XF-mcolscatmax_ew__mcolunzip_ew__o0_to_dst1
// Generated type-safe two-instruction cross-family composition.
// SSA bindings: [{"from_step": 0, "input": "dst1", "output": 0, "to_step": 1}]
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
!pair = !llvm.struct<(!m, !m)>

module {
  func.func @probe_r7_xf_mcolscatmax_ew_mcolunzip_ew_o0_to_dst1(
      %s0_dst_ptr: !llvm.ptr,
      %s0_values_ptr: !llvm.ptr,
      %s0_indices_ptr: !llvm.ptr,
      %s1_dst0_ptr: !llvm.ptr,
      %out_s0_0_ptr: !llvm.ptr,
      %out_s1_0_ptr: !llvm.ptr,
      %out_s1_1_ptr: !llvm.ptr
  ) {
    %desc = arith.constant 1073741856 : i64  // Int32 0x40000020
    %s0_dst_u = llvm.mlir.undef : !m
    %s0_dst_t = ame.msettyp %s0_dst_u, %desc : (!m, i64) -> !m
    %s0_dst = ame.mls.rm %s0_dst_t, %s0_dst_ptr : (!m, !llvm.ptr) -> !m
    %s0_values_u = llvm.mlir.undef : !m
    %s0_values_t = ame.msettyp %s0_values_u, %desc : (!m, i64) -> !m
    %s0_values = ame.mls.rm %s0_values_t, %s0_values_ptr : (!m, !llvm.ptr) -> !m
    %s0_indices_u = llvm.mlir.undef : !m
    %s0_indices_t = ame.msettyp %s0_indices_u, %desc : (!m, i64) -> !m
    %s0_indices = ame.mls.rm %s0_indices_t, %s0_indices_ptr : (!m, !llvm.ptr) -> !m
    %s1_dst0_u = llvm.mlir.undef : !m
    %s1_dst0_t = ame.msettyp %s1_dst0_u, %desc : (!m, i64) -> !m
    %s1_dst0 = ame.mls.rm %s1_dst0_t, %s1_dst0_ptr : (!m, !llvm.ptr) -> !m
    %result_s0_0 = ame.mcolscatmax.ew %s0_dst, %s0_values, %s0_indices : (!m, !m, !m) -> !m
    ame.mss.rm %result_s0_0, %out_s0_0_ptr : (!m, !llvm.ptr) -> ()
    %pair_s1 = ame.mcolunzip.ew %s1_dst0, %result_s0_0 : (!m, !m) -> !pair
    %result_s1_0 = llvm.extractvalue %pair_s1[0] : !pair
    ame.mss.rm %result_s1_0, %out_s1_0_ptr : (!m, !llvm.ptr) -> ()
    %result_s1_1 = llvm.extractvalue %pair_s1[1] : !pair
    ame.mss.rm %result_s1_1, %out_s1_1_ptr : (!m, !llvm.ptr) -> ()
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
