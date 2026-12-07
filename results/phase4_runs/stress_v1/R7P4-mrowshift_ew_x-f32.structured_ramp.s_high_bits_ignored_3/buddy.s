	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_zmmul1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe_mrowshift_ew_x            # -- Begin function probe_mrowshift_ew_x
	.p2align	2
	.type	probe_mrowshift_ew_x,@function
probe_mrowshift_ew_x:                   # @probe_mrowshift_ew_x
	.cfi_startproc
# %bb.0:
	lui	a2, 131840
	addi	a2, a2, 288
	msettyp	m0, a2
	mls.rm	m0, a1
	msettyp	m1, a2
	mls.rm	m1, a0
	li	a0, -1
	slli	a0, a0, 33
	addi	a0, a0, -3
	mrowshift.ew.x	m0, a0, m1
	mss.rm	m0, a1
	ret
.Lfunc_end0:
	.size	probe_mrowshift_ew_x, .Lfunc_end0-probe_mrowshift_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	ame_test_acquire                # -- Begin function ame_test_acquire
	.p2align	2
	.type	ame_test_acquire,@function
ame_test_acquire:                       # @ame_test_acquire
	.cfi_startproc
# %bb.0:
	ame.acquire	a0, zero
	ret
.Lfunc_end1:
	.size	ame_test_acquire, .Lfunc_end1-ame_test_acquire
	.cfi_endproc
                                        # -- End function
	.globl	ame_test_release                # -- Begin function ame_test_release
	.p2align	2
	.type	ame_test_release,@function
ame_test_release:                       # @ame_test_release
	.cfi_startproc
# %bb.0:
	ame.release
	ret
.Lfunc_end2:
	.size	ame_test_release, .Lfunc_end2-ame_test_release
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
