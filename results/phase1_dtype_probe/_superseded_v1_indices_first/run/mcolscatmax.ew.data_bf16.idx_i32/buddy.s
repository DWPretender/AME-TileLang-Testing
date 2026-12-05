	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_zmmul1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe_mcolscatmax_ew            # -- Begin function probe_mcolscatmax_ew
	.p2align	2
	.type	probe_mcolscatmax_ew,@function
probe_mcolscatmax_ew:                   # @probe_mcolscatmax_ew
	.cfi_startproc
# %bb.0:
	lui	a4, 131840
	addi	a4, a4, 272
	msettyp	m0, a4
	mls.rm	m0, a0
	lui	a0, 262144
	addi	a0, a0, 32
	msettyp	m1, a0
	mls.rm	m1, a1
	msettyp	m2, a4
	mls.rm	m2, a2
	mcolscatmax.ew	m0, m1, m2
	mss.rm	m0, a3
	ret
.Lfunc_end0:
	.size	probe_mcolscatmax_ew, .Lfunc_end0-probe_mcolscatmax_ew
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
