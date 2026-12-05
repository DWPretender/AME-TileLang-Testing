// Phase-1 dtype probe: ame.mrowid.ew  data=i32  index=n/a
!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>

module {
  func.func @probe_mrowid_ew(
      %dst_ptr: !llvm.ptr,
      %out0_ptr: !llvm.ptr
  ) {
    %desc = arith.constant 1073741856 : i64  // Int32 0x40000020
    %dst_u = llvm.mlir.undef : !m
    %dst_t = ame.msettyp %dst_u, %desc : (!m, i64) -> !m
    %dst = ame.mls.rm %dst_t, %dst_ptr : (!m, !llvm.ptr) -> !m
    %result = ame.mrowid.ew %dst : (!m) -> !m
    ame.mss.rm %result, %out0_ptr : (!m, !llvm.ptr) -> ()
    return
  }
}
