	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_a2p1_f2p2_d2p2_c2p0_zicsr2p0_zifencei2p0_zmmul1p0_zaamo1p0_zalrsc1p0_zca1p0_zcd1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe_mreducemin_row            # -- Begin function probe_mreducemin_row
	.p2align	1
	.type	probe_mreducemin_row,@function
probe_mreducemin_row:                   # @probe_mreducemin_row
# %bb.0:
	lui	a3, 131840
	addi	a3, a3, 288
	msettyp	m0, a3
	mls.rm	m0, a0
	msettyp	m1, a3
	mls.rm	m1, a1
	mreducemin.row	m0, m1
	mss.rm	m0, a2
	ret
.Lfunc_end0:
	.size	probe_mreducemin_row, .Lfunc_end0-probe_mreducemin_row
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
	.addrsig
