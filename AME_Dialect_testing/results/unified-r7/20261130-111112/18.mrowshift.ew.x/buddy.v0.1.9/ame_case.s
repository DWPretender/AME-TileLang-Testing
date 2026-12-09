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
	addi	sp, sp, -560
	.cfi_def_cfa_offset 560
	sd	ra, 552(sp)                     # 8-byte Folded Spill
	sd	s0, 544(sp)                     # 8-byte Folded Spill
	sd	s1, 536(sp)                     # 8-byte Folded Spill
	sd	s2, 528(sp)                     # 8-byte Folded Spill
	.cfi_offset ra, -8
	.cfi_offset s0, -16
	.cfi_offset s1, -24
	.cfi_offset s2, -32
	mv	s0, a4
	mv	s1, a3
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
	csrr	t2, amestatus
	mgettyp	t1, m0
	addi	t0, sp, 264
	sw	t1, 0(t0)
	addi	t0, sp, 272
	mss.1r	m0, t0
	csrw	amestatus, t2
	msettyp	m0, a3
	mls.rm	m0, a1
	csrr	t2, amestatus
	mgettyp	t1, m0
	mv	t0, sp
	sw	t1, 0(t0)
	addi	t0, sp, 8
	mss.1r	m0, t0
	csrw	amestatus, t2
	msettyp	m1, a3
	mls.rm	m1, a2
	mv	a0, a5
	mv	a1, a6
	mv	s2, a6
	call	ame_before
	csrr	t2, amestatus
	addi	t0, sp, 264
	lw	t1, 0(t0)
	msettyp	m1, t1
	addi	t0, sp, 272
	mls.1r	m1, t0
	csrw	amestatus, t2
	csrr	t2, amestatus
	mv	t0, sp
	lw	t1, 0(t0)
	msettyp	m2, t1
	addi	t0, sp, 8
	mls.1r	m2, t0
	csrw	amestatus, t2
	mrowshift.ew.x	m1, s2, m2
	mss.rm	m1, s1
	mss.rm	m0, s0
	#APP
	csrr	a3, amestatus
	#NO_APP
	ame.release
.LBB0_2:
	mv	a0, a3
	ld	ra, 552(sp)                     # 8-byte Folded Reload
	ld	s0, 544(sp)                     # 8-byte Folded Reload
	ld	s1, 536(sp)                     # 8-byte Folded Reload
	ld	s2, 528(sp)                     # 8-byte Folded Reload
	.cfi_restore ra
	.cfi_restore s0
	.cfi_restore s1
	.cfi_restore s2
	addi	sp, sp, 560
	.cfi_def_cfa_offset 0
	ret
.Lfunc_end0:
	.size	ame_case, .Lfunc_end0-ame_case
	.cfi_endproc
                                        # -- End function
	.globl	ame_before                      # -- Begin function ame_before
	.p2align	2
	.type	ame_before,@function
ame_before:                             # @ame_before
	.cfi_startproc
# %bb.0:
	addi	sp, sp, -272
	.cfi_def_cfa_offset 272
	mrowshift.ew.x	m1, a0, m0
	csrr	t2, amestatus
	mgettyp	t1, m1
	addi	t0, sp, 8
	sw	t1, 0(t0)
	addi	t0, sp, 16
	mss.1r	m1, t0
	csrw	amestatus, t2
	csrr	t2, amestatus
	addi	t0, sp, 8
	lw	t1, 0(t0)
	msettyp	m0, t1
	addi	t0, sp, 16
	mls.1r	m0, t0
	csrw	amestatus, t2
	addi	sp, sp, 272
	.cfi_def_cfa_offset 0
	ret
.Lfunc_end1:
	.size	ame_before, .Lfunc_end1-ame_before
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
