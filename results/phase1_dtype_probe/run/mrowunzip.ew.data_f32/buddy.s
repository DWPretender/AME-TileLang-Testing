	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_zmmul1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe_mrowunzip_ew              # -- Begin function probe_mrowunzip_ew
	.p2align	2
	.type	probe_mrowunzip_ew,@function
probe_mrowunzip_ew:                     # @probe_mrowunzip_ew
	.cfi_startproc
# %bb.0:
	lui	a4, 131840
	addi	a4, a4, 288
	msettyp	m0, a4
	mls.rm	m0, a0
	msettyp	m1, a4
	mls.rm	m1, a1
	mrowunzip.ew	m0, m1
	mss.rm	m0, a2
	mss.rm	m1, a3
	ret
.Lfunc_end0:
	.size	probe_mrowunzip_ew, .Lfunc_end0-probe_mrowunzip_ew
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
