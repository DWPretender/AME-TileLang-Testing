	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_a2p1_f2p2_d2p2_c2p0_zicsr2p0_zifencei2p0_zmmul1p0_zaamo1p0_zalrsc1p0_zca1p0_zcd1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe_mcolid_ew                 # -- Begin function probe_mcolid_ew
	.p2align	1
	.type	probe_mcolid_ew,@function
probe_mcolid_ew:                        # @probe_mcolid_ew
# %bb.0:
	lui	a2, 131840
	addi	a2, a2, 288
	msettyp	m0, a2
	mls.rm	m0, a0
	mcolid.ew	m0
	mss.rm	m0, a1
	ret
.Lfunc_end0:
	.size	probe_mcolid_ew, .Lfunc_end0-probe_mcolid_ew
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
	.addrsig
