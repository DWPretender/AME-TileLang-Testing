// NEGATIVE: result of ame.mcolgather.ew declared as a pair (!llvm.struct<(!m,!m)>)
// although the op returns a single matrix.
// EXPECT: verifier rejects ("op result #0 must be AME matrix target-extension type").

!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>
!pair = !llvm.struct<(!m, !m)>

module {
  func.func @probe_mcolgather_ew(
      %dst_ptr: !llvm.ptr,
      %src_ptr: !llvm.ptr,
      %idx_ptr: !llvm.ptr,
      %out_ptr: !llvm.ptr
  ) {
    %signed_i32 = arith.constant 1073741856 : i64

    %d0 = llvm.mlir.undef : !m
    %d1 = ame.msettyp %d0, %signed_i32 : (!m, i64) -> !m
    %dst = ame.mls.rm %d1, %dst_ptr : (!m, !llvm.ptr) -> !m

    %s0 = llvm.mlir.undef : !m
    %s1 = ame.msettyp %s0, %signed_i32 : (!m, i64) -> !m
    %src = ame.mls.rm %s1, %src_ptr : (!m, !llvm.ptr) -> !m

    %i0 = llvm.mlir.undef : !m
    %i1 = ame.msettyp %i0, %signed_i32 : (!m, i64) -> !m
    %indices = ame.mls.rm %i1, %idx_ptr : (!m, !llvm.ptr) -> !m

    // FAULT: result type is a struct, the op only produces one matrix.
    %result = ame.mcolgather.ew %dst, %src, %indices :
        (!m, !m, !m) -> !pair

    %r0 = llvm.extractvalue %result[0] : !pair
    ame.mss.rm %r0, %out_ptr : (!m, !llvm.ptr) -> ()

    return
  }
}
