	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_zmmul1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe                           # -- Begin function probe
	.p2align	2
	.type	probe,@function
probe:                                  # @probe
	.cfi_startproc
# %bb.0:
	lui	a1, 262144
	addi	a1, a1, 32
	msettyp	m0, a1
	mls.rm	m0, a0
	mss.rm	m0, a0
	ret
.Lfunc_end0:
	.size	probe, .Lfunc_end0-probe
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
