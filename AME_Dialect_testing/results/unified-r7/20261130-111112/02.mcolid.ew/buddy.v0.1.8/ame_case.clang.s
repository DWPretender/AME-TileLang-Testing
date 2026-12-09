	.attribute	4, 16
	.file	"LLVMDialectModule"
	.text
	.globl	ame_case                        # -- Begin function ame_case
	.p2align	2
	.type	ame_case,@function
ame_case:                               # @ame_case
	.cfi_startproc
# %bb.0:
	ame.acquire	a2, zero
	andi	a3, a2, 1
	beqz	a3, .LBB0_2
# %bb.1:
	lui	a2, 262144
	addi	a2, a2, 32
	#APP
	csrw	amestatus, zero
	#NO_APP
	msettyp	m0, a2
	mls.rm	m0, a0
	mcolid.ew	m0
	mss.rm	m0, a1
	#APP
	csrr	a2, amestatus
	#NO_APP
	ame.release
.LBB0_2:
	mv	a0, a2
	ret
.Lfunc_end0:
	.size	ame_case, .Lfunc_end0-ame_case
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
