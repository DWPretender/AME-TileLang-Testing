	.attribute	4, 16
	.attribute	5, "rv64i2p1_m2p0_a2p1_f2p2_d2p2_c2p0_zicsr2p0_zmmul1p0_zaamo1p0_zalrsc1p0_zca1p0_zcd1p0_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	probe_r7_combo_02_mcolzip_only  # -- Begin function probe_r7_combo_02_mcolzip_only
	.p2align	1
	.type	probe_r7_combo_02_mcolzip_only,@function
probe_r7_combo_02_mcolzip_only:         # @probe_r7_combo_02_mcolzip_only
	.cfi_startproc
# %bb.0:
	lui	a4, 262144
	addi	a4, a4, 32
	msettyp	m0, a4
	mls.rm	m0, a0
	msettyp	m1, a4
	mls.rm	m1, a1
	mcolzip.ew	m0, m1
	mss.rm	m0, a2
	mss.rm	m1, a3
	ret
.Lfunc_end0:
	.size	probe_r7_combo_02_mcolzip_only, .Lfunc_end0-probe_r7_combo_02_mcolzip_only
	.cfi_endproc
                                        # -- End function
	.globl	ame_test_acquire                # -- Begin function ame_test_acquire
	.p2align	1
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
	.p2align	1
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
