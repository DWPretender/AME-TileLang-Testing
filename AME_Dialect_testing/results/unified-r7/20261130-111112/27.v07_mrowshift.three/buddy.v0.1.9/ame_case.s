	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_f2p2_d2p2_zicsr2p0_zmmul1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	ame_case                        # -- Begin function ame_case
	.p2align	2
	.type	ame_case,@function
ame_case:                               # @ame_case
	.cfi_startproc
# %bb.0:
	ame.acquire	a5, zero
	andi	a7, a5, 1
	beqz	a7, .LBB0_2
# %bb.1:
	lui	a5, 262144
	addi	a5, a5, 32
	#APP
	csrw	amestatus, zero
	#NO_APP
	msettyp	m0, a5
	mls.rm	m0, a0
	msettyp	m1, a5
	mls.rm	m1, a1
	msettyp	m2, a5
	mls.rm	m2, a2
	mrowshift.ew.x	m0, a6, m1
	mss.rm	m0, a3
	mss.rm	m2, a4
	#APP
	csrr	a5, amestatus
	#NO_APP
	ame.release
.LBB0_2:
	mv	a0, a5
	ret
.Lfunc_end0:
	.size	ame_case, .Lfunc_end0-ame_case
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
