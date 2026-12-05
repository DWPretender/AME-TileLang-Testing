	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_zmmul1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe_mrowid_ew                 # -- Begin function probe_mrowid_ew
	.p2align	2
	.type	probe_mrowid_ew,@function
probe_mrowid_ew:                        # @probe_mrowid_ew
	.cfi_startproc
# %bb.0:
	lui	a2, 131840
	addi	a2, a2, 288
	msettyp	m0, a2
	mls.rm	m0, a0
	mrowid.ew	m0
	mss.rm	m0, a1
	ret
.Lfunc_end0:
	.size	probe_mrowid_ew, .Lfunc_end0-probe_mrowid_ew
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
