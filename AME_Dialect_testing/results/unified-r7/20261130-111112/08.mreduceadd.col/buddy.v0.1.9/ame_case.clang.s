	.attribute	4, 16
	.file	"LLVMDialectModule"
	.text
	.globl	ame_case                        # -- Begin function ame_case
	.p2align	2
	.type	ame_case,@function
ame_case:                               # @ame_case
	.cfi_startproc
# %bb.0:
	ame.acquire	a3, zero
	andi	a4, a3, 1
	beqz	a4, .LBB0_2
# %bb.1:
	lui	a3, 262144
	addi	a3, a3, 32
	#APP
	csrw	amestatus, zero
	#NO_APP
	msettyp	m0, a3
	mls.rm	m0, a0
	msettyp	m1, a3
	mls.rm	m1, a1
	mreduceadd.col	m0, m1
	mss.rm	m0, a2
	#APP
	csrr	a3, amestatus
	#NO_APP
	ame.release
.LBB0_2:
	mv	a0, a3
	ret
.Lfunc_end0:
	.size	ame_case, .Lfunc_end0-ame_case
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
