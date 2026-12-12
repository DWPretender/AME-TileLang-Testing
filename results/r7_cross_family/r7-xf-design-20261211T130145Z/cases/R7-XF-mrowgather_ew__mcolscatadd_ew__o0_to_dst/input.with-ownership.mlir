// R7-XF-mrowgather_ew__mcolscatadd_ew__o0_to_dst
// Generated type-safe two-instruction cross-family composition.
// SSA bindings: [{"from_step": 0, "input": "dst", "output": 0, "to_step": 1}]
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_r7_xf_mrowgather_ew_mcolscatadd_ew_o0_to_dst(
      %s0_src_ptr: !llvm.ptr,
      %s0_indices_ptr: !llvm.ptr,
      %s1_values_ptr: !llvm.ptr,
      %s1_indices_ptr: !llvm.ptr,
      %out_s0_0_ptr: !llvm.ptr,
      %out_s1_0_ptr: !llvm.ptr
  ) {
    %desc = arith.constant 1073741856 : i64  // Int32 0x40000020
    %s0_src_u = llvm.mlir.undef : !m
    %s0_src_t = ame.msettyp %s0_src_u, %desc : (!m, i64) -> !m
    %s0_src = ame.mls.rm %s0_src_t, %s0_src_ptr : (!m, !llvm.ptr) -> !m
    %s0_indices_u = llvm.mlir.undef : !m
    %s0_indices_t = ame.msettyp %s0_indices_u, %desc : (!m, i64) -> !m
    %s0_indices = ame.mls.rm %s0_indices_t, %s0_indices_ptr : (!m, !llvm.ptr) -> !m
    %s1_values_u = llvm.mlir.undef : !m
    %s1_values_t = ame.msettyp %s1_values_u, %desc : (!m, i64) -> !m
    %s1_values = ame.mls.rm %s1_values_t, %s1_values_ptr : (!m, !llvm.ptr) -> !m
    %s1_indices_u = llvm.mlir.undef : !m
    %s1_indices_t = ame.msettyp %s1_indices_u, %desc : (!m, i64) -> !m
    %s1_indices = ame.mls.rm %s1_indices_t, %s1_indices_ptr : (!m, !llvm.ptr) -> !m
    %dst_s0_u = llvm.mlir.undef : !m
    %dst_s0_t = ame.msettyp %dst_s0_u, %desc : (!m, i64) -> !m
    %dst_s0 = ame.mls.rm %dst_s0_t, %out_s0_0_ptr : (!m, !llvm.ptr) -> !m
    %result_s0_0 = ame.mrowgather.ew %dst_s0, %s0_src, %s0_indices : (!m, !m, !m) -> !m
    ame.mss.rm %result_s0_0, %out_s0_0_ptr : (!m, !llvm.ptr) -> ()
    %result_s1_0 = ame.mcolscatadd.ew %result_s0_0, %s1_values, %s1_indices : (!m, !m, !m) -> !m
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
