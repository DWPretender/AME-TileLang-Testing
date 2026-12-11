	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_zmmul1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe_r7_combo_02_mcolzip_only  # -- Begin function probe_r7_combo_02_mcolzip_only
	.p2align	2
	.type	probe_r7_combo_02_mcolzip_only,@function
probe_r7_combo_02_mcolzip_only:         # @probe_r7_combo_02_mcolzip_only
	.cfi_startproc
# %bb.0:
	lui	a4, 262144
	addi	a4, a4, 32
	msettyp	m0, a4
	mls.rm	m0, a0
	msettyp	m1, a4
	mls.rm	m1, a1
	mcolzip.ew	m0, m1
	mss.rm	m0, a2
	mss.rm	m1, a3
	ret
.Lfunc_end0:
	.size	probe_r7_combo_02_mcolzip_only, .Lfunc_end0-probe_r7_combo_02_mcolzip_only
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
