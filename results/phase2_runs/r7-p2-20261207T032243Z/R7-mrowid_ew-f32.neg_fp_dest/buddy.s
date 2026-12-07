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
	lui	a1, 131840
	addi	a1, a1, 288
	msettyp	m0, a1
	mls.rm	m0, a0
	mrowid.ew	m0
	mss.rm	m0, a0
	ret
.Lfunc_end0:
	.size	probe_mrowid_ew, .Lfunc_end0-probe_mrowid_ew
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
