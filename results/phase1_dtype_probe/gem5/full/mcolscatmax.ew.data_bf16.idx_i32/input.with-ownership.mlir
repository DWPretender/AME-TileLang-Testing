// Phase-1 dtype probe: ame.mcolscatmax.ew  data=bf16  index=i32
!m = !llvm.target<"riscv.ztt.matrix", bf16, 4, 4>
!mx = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mcolscatmax_ew(
      %dst_ptr: !llvm.ptr,
      %values_ptr: !llvm.ptr,
      %indices_ptr: !llvm.ptr,
      %out0_ptr: !llvm.ptr
  ) {
    %desc = arith.constant 540016912 : i64  // BF16 0x20300110
    %xdesc = arith.constant 1073741856 : i64  // Int32 0x40000020
    %dst_u = llvm.mlir.undef : !m
    %dst_t = ame.msettyp %dst_u, %desc : (!m, i64) -> !m
    %dst = ame.mls.rm %dst_t, %dst_ptr : (!m, !llvm.ptr) -> !m
    %values_u = llvm.mlir.undef : !m
    %values_t = ame.msettyp %values_u, %desc : (!m, i64) -> !m
    %values = ame.mls.rm %values_t, %values_ptr : (!m, !llvm.ptr) -> !m
    %indices_u = llvm.mlir.undef : !mx
    %indices_t = ame.msettyp %indices_u, %xdesc : (!mx, i64) -> !mx
    %indices = ame.mls.rm %indices_t, %indices_ptr : (!mx, !llvm.ptr) -> !mx
    %result = ame.mcolscatmax.ew %dst, %values, %indices : (!m, !m, !mx) -> !m
    ame.mss.rm %result, %out0_ptr : (!m, !llvm.ptr) -> ()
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
