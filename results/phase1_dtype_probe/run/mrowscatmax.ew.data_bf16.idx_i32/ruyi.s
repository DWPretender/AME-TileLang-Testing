	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_a2p1_f2p2_d2p2_c2p0_zicsr2p0_zifencei2p0_zmmul1p0_zaamo1p0_zalrsc1p0_zca1p0_zcd1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe_mrowscatmax_ew            # -- Begin function probe_mrowscatmax_ew
	.p2align	1
	.type	probe_mrowscatmax_ew,@function
probe_mrowscatmax_ew:                   # @probe_mrowscatmax_ew
# %bb.0:
	lui	a4, 131840
	addi	a4, a4, 272
	msettyp	m0, a4
	mls.rm	m0, a0
	msettyp	m1, a4
	mls.rm	m1, a1
	lui	a0, 262144
	addi	a0, a0, 32
	msettyp	m2, a0
	mls.rm	m2, a2
	mrowscatmax.ew	m0, m1, m2
	mss.rm	m0, a3
	ret
.Lfunc_end0:
	.size	probe_mrowscatmax_ew, .Lfunc_end0-probe_mrowscatmax_ew
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
	.addrsig
