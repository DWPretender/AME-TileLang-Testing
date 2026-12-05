	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_zmmul1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe_mrowshift_ew_x            # -- Begin function probe_mrowshift_ew_x
	.p2align	2
	.type	probe_mrowshift_ew_x,@function
probe_mrowshift_ew_x:                   # @probe_mrowshift_ew_x
	.cfi_startproc
# %bb.0:
	lui	a3, 131840
	addi	a3, a3, 288
	msettyp	m0, a3
	mls.rm	m0, a0
	msettyp	m1, a3
	mls.rm	m1, a1
	li	a0, 1
	mrowshift.ew.x	m0, a0, m1
	mss.rm	m0, a2
	ret
.Lfunc_end0:
	.size	probe_mrowshift_ew_x, .Lfunc_end0-probe_mrowshift_ew_x
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
