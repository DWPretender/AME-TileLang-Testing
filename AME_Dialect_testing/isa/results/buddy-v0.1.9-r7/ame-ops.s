	.attribute	4, 16
	.attribute	5, "rv64i2p1_xame0p6"
	.file	"LLVMDialectModule"
	.text
	.globl	ame_acquire                     # -- Begin function ame_acquire
	.p2align	2
	.type	ame_acquire,@function
ame_acquire:                            # @ame_acquire
	.cfi_startproc
# %bb.0:
	ame.acquire	a0, a0
	ret
.Lfunc_end0:
	.size	ame_acquire, .Lfunc_end0-ame_acquire
	.cfi_endproc
                                        # -- End function
	.globl	ame_release                     # -- Begin function ame_release
	.p2align	2
	.type	ame_release,@function
ame_release:                            # @ame_release
	.cfi_startproc
# %bb.0:
	ame.release
	ret
.Lfunc_end1:
	.size	ame_release, .Lfunc_end1-ame_release
	.cfi_endproc
                                        # -- End function
	.globl	agettyp                         # -- Begin function agettyp
	.p2align	2
	.type	agettyp,@function
agettyp:                                # @agettyp
	.cfi_startproc
# %bb.0:
	agettyp	a0, acc0
	ret
.Lfunc_end2:
	.size	agettyp, .Lfunc_end2-agettyp
	.cfi_endproc
                                        # -- End function
	.globl	asettyp                         # -- Begin function asettyp
	.p2align	2
	.type	asettyp,@function
asettyp:                                # @asettyp
	.cfi_startproc
# %bb.0:
	asettyp	acc0, a0
	ret
.Lfunc_end3:
	.size	asettyp, .Lfunc_end3-asettyp
	.cfi_endproc
                                        # -- End function
	.globl	mabs_ew                         # -- Begin function mabs_ew
	.p2align	2
	.type	mabs_ew,@function
mabs_ew:                                # @mabs_ew
	.cfi_startproc
# %bb.0:
	mabs.ew	m0, m1
	ret
.Lfunc_end4:
	.size	mabs_ew, .Lfunc_end4-mabs_ew
	.cfi_endproc
                                        # -- End function
	.globl	mabsdiff_ew                     # -- Begin function mabsdiff_ew
	.p2align	2
	.type	mabsdiff_ew,@function
mabsdiff_ew:                            # @mabsdiff_ew
	.cfi_startproc
# %bb.0:
	mabsdiff.ew	m0, m1, m2
	ret
.Lfunc_end5:
	.size	mabsdiff_ew, .Lfunc_end5-mabsdiff_ew
	.cfi_endproc
                                        # -- End function
	.globl	mabsdiff_ew_x                   # -- Begin function mabsdiff_ew_x
	.p2align	2
	.type	mabsdiff_ew_x,@function
mabsdiff_ew_x:                          # @mabsdiff_ew_x
	.cfi_startproc
# %bb.0:
	mabsdiff.ew.x	m0, a0, m1
	ret
.Lfunc_end6:
	.size	mabsdiff_ew_x, .Lfunc_end6-mabsdiff_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	madd_ew                         # -- Begin function madd_ew
	.p2align	2
	.type	madd_ew,@function
madd_ew:                                # @madd_ew
	.cfi_startproc
# %bb.0:
	madd.ew	m0, m1, m2
	ret
.Lfunc_end7:
	.size	madd_ew, .Lfunc_end7-madd_ew
	.cfi_endproc
                                        # -- End function
	.globl	madd_ew_x                       # -- Begin function madd_ew_x
	.p2align	2
	.type	madd_ew_x,@function
madd_ew_x:                              # @madd_ew_x
	.cfi_startproc
# %bb.0:
	madd.ew.x	m0, a0, m1
	ret
.Lfunc_end8:
	.size	madd_ew_x, .Lfunc_end8-madd_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mand_ew                         # -- Begin function mand_ew
	.p2align	2
	.type	mand_ew,@function
mand_ew:                                # @mand_ew
	.cfi_startproc
# %bb.0:
	mand.ew	m0, m1, m2
	ret
.Lfunc_end9:
	.size	mand_ew, .Lfunc_end9-mand_ew
	.cfi_endproc
                                        # -- End function
	.globl	mand_ew_x                       # -- Begin function mand_ew_x
	.p2align	2
	.type	mand_ew_x,@function
mand_ew_x:                              # @mand_ew_x
	.cfi_startproc
# %bb.0:
	mand.ew.x	m0, a0, m1
	ret
.Lfunc_end10:
	.size	mand_ew_x, .Lfunc_end10-mand_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mandnot_ew                      # -- Begin function mandnot_ew
	.p2align	2
	.type	mandnot_ew,@function
mandnot_ew:                             # @mandnot_ew
	.cfi_startproc
# %bb.0:
	mandnot.ew	m0, m1, m2
	ret
.Lfunc_end11:
	.size	mandnot_ew, .Lfunc_end11-mandnot_ew
	.cfi_endproc
                                        # -- End function
	.globl	mandnot_ew_x                    # -- Begin function mandnot_ew_x
	.p2align	2
	.type	mandnot_ew_x,@function
mandnot_ew_x:                           # @mandnot_ew_x
	.cfi_startproc
# %bb.0:
	mandnot.ew.x	m0, a0, m1
	ret
.Lfunc_end12:
	.size	mandnot_ew_x, .Lfunc_end12-mandnot_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mcmovge_ew                      # -- Begin function mcmovge_ew
	.p2align	2
	.type	mcmovge_ew,@function
mcmovge_ew:                             # @mcmovge_ew
	.cfi_startproc
# %bb.0:
	mcmovge.ew	m0, m1, m2
	ret
.Lfunc_end13:
	.size	mcmovge_ew, .Lfunc_end13-mcmovge_ew
	.cfi_endproc
                                        # -- End function
	.globl	mcmovlt_ew                      # -- Begin function mcmovlt_ew
	.p2align	2
	.type	mcmovlt_ew,@function
mcmovlt_ew:                             # @mcmovlt_ew
	.cfi_startproc
# %bb.0:
	mcmovlt.ew	m0, m1, m2
	ret
.Lfunc_end14:
	.size	mcmovlt_ew, .Lfunc_end14-mcmovlt_ew
	.cfi_endproc
                                        # -- End function
	.globl	mcmpge_ew                       # -- Begin function mcmpge_ew
	.p2align	2
	.type	mcmpge_ew,@function
mcmpge_ew:                              # @mcmpge_ew
	.cfi_startproc
# %bb.0:
	mcmpge.ew	m0, m1, m2
	ret
.Lfunc_end15:
	.size	mcmpge_ew, .Lfunc_end15-mcmpge_ew
	.cfi_endproc
                                        # -- End function
	.globl	mcmpge_ew_x                     # -- Begin function mcmpge_ew_x
	.p2align	2
	.type	mcmpge_ew_x,@function
mcmpge_ew_x:                            # @mcmpge_ew_x
	.cfi_startproc
# %bb.0:
	mcmpge.ew.x	m0, a0, m1
	ret
.Lfunc_end16:
	.size	mcmpge_ew_x, .Lfunc_end16-mcmpge_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mcmplt_ew                       # -- Begin function mcmplt_ew
	.p2align	2
	.type	mcmplt_ew,@function
mcmplt_ew:                              # @mcmplt_ew
	.cfi_startproc
# %bb.0:
	mcmplt.ew	m0, m1, m2
	ret
.Lfunc_end17:
	.size	mcmplt_ew, .Lfunc_end17-mcmplt_ew
	.cfi_endproc
                                        # -- End function
	.globl	mcmplt_ew_x                     # -- Begin function mcmplt_ew_x
	.p2align	2
	.type	mcmplt_ew_x,@function
mcmplt_ew_x:                            # @mcmplt_ew_x
	.cfi_startproc
# %bb.0:
	mcmplt.ew.x	m0, a0, m1
	ret
.Lfunc_end18:
	.size	mcmplt_ew_x, .Lfunc_end18-mcmplt_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mcolbcast_ew_x                  # -- Begin function mcolbcast_ew_x
	.p2align	2
	.type	mcolbcast_ew_x,@function
mcolbcast_ew_x:                         # @mcolbcast_ew_x
	.cfi_startproc
# %bb.0:
	mcolbcast.ew.x	m0, a0, m1
	ret
.Lfunc_end19:
	.size	mcolbcast_ew_x, .Lfunc_end19-mcolbcast_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mcolgather_ew                   # -- Begin function mcolgather_ew
	.p2align	2
	.type	mcolgather_ew,@function
mcolgather_ew:                          # @mcolgather_ew
	.cfi_startproc
# %bb.0:
	mcolgather.ew	m0, m1, m2
	ret
.Lfunc_end20:
	.size	mcolgather_ew, .Lfunc_end20-mcolgather_ew
	.cfi_endproc
                                        # -- End function
	.globl	mcolid_ew                       # -- Begin function mcolid_ew
	.p2align	2
	.type	mcolid_ew,@function
mcolid_ew:                              # @mcolid_ew
	.cfi_startproc
# %bb.0:
	mcolid.ew	m0
	ret
.Lfunc_end21:
	.size	mcolid_ew, .Lfunc_end21-mcolid_ew
	.cfi_endproc
                                        # -- End function
	.globl	mcolshift_ew_x                  # -- Begin function mcolshift_ew_x
	.p2align	2
	.type	mcolshift_ew_x,@function
mcolshift_ew_x:                         # @mcolshift_ew_x
	.cfi_startproc
# %bb.0:
	mcolshift.ew.x	m0, a0, m1
	ret
.Lfunc_end22:
	.size	mcolshift_ew_x, .Lfunc_end22-mcolshift_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mcolunzip_ew                    # -- Begin function mcolunzip_ew
	.p2align	2
	.type	mcolunzip_ew,@function
mcolunzip_ew:                           # @mcolunzip_ew
	.cfi_startproc
# %bb.0:
	mcolunzip.ew	m0, m1
	ret
.Lfunc_end23:
	.size	mcolunzip_ew, .Lfunc_end23-mcolunzip_ew
	.cfi_endproc
                                        # -- End function
	.globl	mcolzip_ew                      # -- Begin function mcolzip_ew
	.p2align	2
	.type	mcolzip_ew,@function
mcolzip_ew:                             # @mcolzip_ew
	.cfi_startproc
# %bb.0:
	mcolzip.ew	m0, m1
	ret
.Lfunc_end24:
	.size	mcolzip_ew, .Lfunc_end24-mcolzip_ew
	.cfi_endproc
                                        # -- End function
	.globl	mconv_ew                        # -- Begin function mconv_ew
	.p2align	2
	.type	mconv_ew,@function
mconv_ew:                               # @mconv_ew
	.cfi_startproc
# %bb.0:
	mconv.ew	m0, m1
	ret
.Lfunc_end25:
	.size	mconv_ew, .Lfunc_end25-mconv_ew
	.cfi_endproc
                                        # -- End function
	.globl	mbcast_m_x                      # -- Begin function mbcast_m_x
	.p2align	2
	.type	mbcast_m_x,@function
mbcast_m_x:                             # @mbcast_m_x
	.cfi_startproc
# %bb.0:
	mbcast.m.x	m0, a0, a1
	ret
.Lfunc_end26:
	.size	mbcast_m_x, .Lfunc_end26-mbcast_m_x
	.cfi_endproc
                                        # -- End function
	.globl	mcos_ew                         # -- Begin function mcos_ew
	.p2align	2
	.type	mcos_ew,@function
mcos_ew:                                # @mcos_ew
	.cfi_startproc
# %bb.0:
	mcos.ew	m0, m1
	ret
.Lfunc_end27:
	.size	mcos_ew, .Lfunc_end27-mcos_ew
	.cfi_endproc
                                        # -- End function
	.globl	mexp2_ew                        # -- Begin function mexp2_ew
	.p2align	2
	.type	mexp2_ew,@function
mexp2_ew:                               # @mexp2_ew
	.cfi_startproc
# %bb.0:
	mexp2.ew	m0, m1
	ret
.Lfunc_end28:
	.size	mexp2_ew, .Lfunc_end28-mexp2_ew
	.cfi_endproc
                                        # -- End function
	.globl	mfrintm_ew                      # -- Begin function mfrintm_ew
	.p2align	2
	.type	mfrintm_ew,@function
mfrintm_ew:                             # @mfrintm_ew
	.cfi_startproc
# %bb.0:
	mfrintm.ew	m0, m1
	ret
.Lfunc_end29:
	.size	mfrintm_ew, .Lfunc_end29-mfrintm_ew
	.cfi_endproc
                                        # -- End function
	.globl	mfrintn_ew                      # -- Begin function mfrintn_ew
	.p2align	2
	.type	mfrintn_ew,@function
mfrintn_ew:                             # @mfrintn_ew
	.cfi_startproc
# %bb.0:
	mfrintn.ew	m0, m1
	ret
.Lfunc_end30:
	.size	mfrintn_ew, .Lfunc_end30-mfrintn_ew
	.cfi_endproc
                                        # -- End function
	.globl	mfrintp_ew                      # -- Begin function mfrintp_ew
	.p2align	2
	.type	mfrintp_ew,@function
mfrintp_ew:                             # @mfrintp_ew
	.cfi_startproc
# %bb.0:
	mfrintp.ew	m0, m1
	ret
.Lfunc_end31:
	.size	mfrintp_ew, .Lfunc_end31-mfrintp_ew
	.cfi_endproc
                                        # -- End function
	.globl	mfrintz_ew                      # -- Begin function mfrintz_ew
	.p2align	2
	.type	mfrintz_ew,@function
mfrintz_ew:                             # @mfrintz_ew
	.cfi_startproc
# %bb.0:
	mfrintz.ew	m0, m1
	ret
.Lfunc_end32:
	.size	mfrintz_ew, .Lfunc_end32-mfrintz_ew
	.cfi_endproc
                                        # -- End function
	.globl	mgettyp                         # -- Begin function mgettyp
	.p2align	2
	.type	mgettyp,@function
mgettyp:                                # @mgettyp
	.cfi_startproc
# %bb.0:
	mgettyp	a0, m0
	ret
.Lfunc_end33:
	.size	mgettyp, .Lfunc_end33-mgettyp
	.cfi_endproc
                                        # -- End function
	.globl	mhdiff_ew                       # -- Begin function mhdiff_ew
	.p2align	2
	.type	mhdiff_ew,@function
mhdiff_ew:                              # @mhdiff_ew
	.cfi_startproc
# %bb.0:
	mhdiff.ew	m0, m1, m2
	ret
.Lfunc_end34:
	.size	mhdiff_ew, .Lfunc_end34-mhdiff_ew
	.cfi_endproc
                                        # -- End function
	.globl	mhdiff_ew_x                     # -- Begin function mhdiff_ew_x
	.p2align	2
	.type	mhdiff_ew_x,@function
mhdiff_ew_x:                            # @mhdiff_ew_x
	.cfi_startproc
# %bb.0:
	mhdiff.ew.x	m0, a0, m1
	ret
.Lfunc_end35:
	.size	mhdiff_ew_x, .Lfunc_end35-mhdiff_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mldexp_ew                       # -- Begin function mldexp_ew
	.p2align	2
	.type	mldexp_ew,@function
mldexp_ew:                              # @mldexp_ew
	.cfi_startproc
# %bb.0:
	mldexp.ew	m0, m1, m2
	ret
.Lfunc_end36:
	.size	mldexp_ew, .Lfunc_end36-mldexp_ew
	.cfi_endproc
                                        # -- End function
	.globl	mldexp_ew_x                     # -- Begin function mldexp_ew_x
	.p2align	2
	.type	mldexp_ew_x,@function
mldexp_ew_x:                            # @mldexp_ew_x
	.cfi_startproc
# %bb.0:
	mldexp.ew.x	m0, a0, m1
	ret
.Lfunc_end37:
	.size	mldexp_ew_x, .Lfunc_end37-mldexp_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mldexpacc_ew                    # -- Begin function mldexpacc_ew
	.p2align	2
	.type	mldexpacc_ew,@function
mldexpacc_ew:                           # @mldexpacc_ew
	.cfi_startproc
# %bb.0:
	mldexpacc.ew	m0, m1, m2
	ret
.Lfunc_end38:
	.size	mldexpacc_ew, .Lfunc_end38-mldexpacc_ew
	.cfi_endproc
                                        # -- End function
	.globl	mldexpacc_ew_x                  # -- Begin function mldexpacc_ew_x
	.p2align	2
	.type	mldexpacc_ew_x,@function
mldexpacc_ew_x:                         # @mldexpacc_ew_x
	.cfi_startproc
# %bb.0:
	mldexpacc.ew.x	m0, a0, m1
	ret
.Lfunc_end39:
	.size	mldexpacc_ew_x, .Lfunc_end39-mldexpacc_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mlog2_ew                        # -- Begin function mlog2_ew
	.p2align	2
	.type	mlog2_ew,@function
mlog2_ew:                               # @mlog2_ew
	.cfi_startproc
# %bb.0:
	mlog2.ew	m0, m1
	ret
.Lfunc_end40:
	.size	mlog2_ew, .Lfunc_end40-mlog2_ew
	.cfi_endproc
                                        # -- End function
	.globl	mlog2sub_ew                     # -- Begin function mlog2sub_ew
	.p2align	2
	.type	mlog2sub_ew,@function
mlog2sub_ew:                            # @mlog2sub_ew
	.cfi_startproc
# %bb.0:
	mlog2sub.ew	m0, m1, m2
	ret
.Lfunc_end41:
	.size	mlog2sub_ew, .Lfunc_end41-mlog2sub_ew
	.cfi_endproc
                                        # -- End function
	.globl	mlog2sub_ew_x                   # -- Begin function mlog2sub_ew_x
	.p2align	2
	.type	mlog2sub_ew_x,@function
mlog2sub_ew_x:                          # @mlog2sub_ew_x
	.cfi_startproc
# %bb.0:
	mlog2sub.ew.x	m0, a0, m1
	ret
.Lfunc_end42:
	.size	mlog2sub_ew_x, .Lfunc_end42-mlog2sub_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mls_1r                          # -- Begin function mls_1r
	.p2align	2
	.type	mls_1r,@function
mls_1r:                                 # @mls_1r
	.cfi_startproc
# %bb.0:
	mls.1r	m0, a0
	ret
.Lfunc_end43:
	.size	mls_1r, .Lfunc_end43-mls_1r
	.cfi_endproc
                                        # -- End function
	.globl	mls_cm                          # -- Begin function mls_cm
	.p2align	2
	.type	mls_cm,@function
mls_cm:                                 # @mls_cm
	.cfi_startproc
# %bb.0:
	mls.cm	m0, a0
	ret
.Lfunc_end44:
	.size	mls_cm, .Lfunc_end44-mls_cm
	.cfi_endproc
                                        # -- End function
	.globl	mls_rm                          # -- Begin function mls_rm
	.p2align	2
	.type	mls_rm,@function
mls_rm:                                 # @mls_rm
	.cfi_startproc
# %bb.0:
	mls.rm	m0, a0
	ret
.Lfunc_end45:
	.size	mls_rm, .Lfunc_end45-mls_rm
	.cfi_endproc
                                        # -- End function
	.globl	mls_st                          # -- Begin function mls_st
	.p2align	2
	.type	mls_st,@function
mls_st:                                 # @mls_st
	.cfi_startproc
# %bb.0:
	mls.st	m0, (a0), a1
	ret
.Lfunc_end46:
	.size	mls_st, .Lfunc_end46-mls_st
	.cfi_endproc
                                        # -- End function
	.globl	mls_tst                         # -- Begin function mls_tst
	.p2align	2
	.type	mls_tst,@function
mls_tst:                                # @mls_tst
	.cfi_startproc
# %bb.0:
	mls.tst	m0, (a0), a1
	ret
.Lfunc_end47:
	.size	mls_tst, .Lfunc_end47-mls_tst
	.cfi_endproc
                                        # -- End function
	.globl	mmax_ew                         # -- Begin function mmax_ew
	.p2align	2
	.type	mmax_ew,@function
mmax_ew:                                # @mmax_ew
	.cfi_startproc
# %bb.0:
	mmax.ew	m0, m1, m2
	ret
.Lfunc_end48:
	.size	mmax_ew, .Lfunc_end48-mmax_ew
	.cfi_endproc
                                        # -- End function
	.globl	mmax_ew_x                       # -- Begin function mmax_ew_x
	.p2align	2
	.type	mmax_ew_x,@function
mmax_ew_x:                              # @mmax_ew_x
	.cfi_startproc
# %bb.0:
	mmax.ew.x	m0, a0, m1
	ret
.Lfunc_end49:
	.size	mmax_ew_x, .Lfunc_end49-mmax_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mmean_ew                        # -- Begin function mmean_ew
	.p2align	2
	.type	mmean_ew,@function
mmean_ew:                               # @mmean_ew
	.cfi_startproc
# %bb.0:
	mmean.ew	m0, m1, m2
	ret
.Lfunc_end50:
	.size	mmean_ew, .Lfunc_end50-mmean_ew
	.cfi_endproc
                                        # -- End function
	.globl	mmean_ew_x                      # -- Begin function mmean_ew_x
	.p2align	2
	.type	mmean_ew_x,@function
mmean_ew_x:                             # @mmean_ew_x
	.cfi_startproc
# %bb.0:
	mmean.ew.x	m0, a0, m1
	ret
.Lfunc_end51:
	.size	mmean_ew_x, .Lfunc_end51-mmean_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mmin_ew                         # -- Begin function mmin_ew
	.p2align	2
	.type	mmin_ew,@function
mmin_ew:                                # @mmin_ew
	.cfi_startproc
# %bb.0:
	mmin.ew	m0, m1, m2
	ret
.Lfunc_end52:
	.size	mmin_ew, .Lfunc_end52-mmin_ew
	.cfi_endproc
                                        # -- End function
	.globl	mmin_ew_x                       # -- Begin function mmin_ew_x
	.p2align	2
	.type	mmin_ew_x,@function
mmin_ew_x:                              # @mmin_ew_x
	.cfi_startproc
# %bb.0:
	mmin.ew.x	m0, a0, m1
	ret
.Lfunc_end53:
	.size	mmin_ew_x, .Lfunc_end53-mmin_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mmov_m_a                        # -- Begin function mmov_m_a
	.p2align	2
	.type	mmov_m_a,@function
mmov_m_a:                               # @mmov_m_a
	.cfi_startproc
# %bb.0:
	mmov.m.a	m0, acc0
	ret
.Lfunc_end54:
	.size	mmov_m_a, .Lfunc_end54-mmov_m_a
	.cfi_endproc
                                        # -- End function
	.globl	mmov_a_m                        # -- Begin function mmov_a_m
	.p2align	2
	.type	mmov_a_m,@function
mmov_a_m:                               # @mmov_a_m
	.cfi_startproc
# %bb.0:
	mmov.a.m	acc0, m0
	ret
.Lfunc_end55:
	.size	mmov_a_m, .Lfunc_end55-mmov_a_m
	.cfi_endproc
                                        # -- End function
	.globl	mmov_m_m                        # -- Begin function mmov_m_m
	.p2align	2
	.type	mmov_m_m,@function
mmov_m_m:                               # @mmov_m_m
	.cfi_startproc
# %bb.0:
	mmov.m.m	m0, m1
	ret
.Lfunc_end56:
	.size	mmov_m_m, .Lfunc_end56-mmov_m_m
	.cfi_endproc
                                        # -- End function
	.globl	mmove8_m_x                      # -- Begin function mmove8_m_x
	.p2align	2
	.type	mmove8_m_x,@function
mmove8_m_x:                             # @mmove8_m_x
	.cfi_startproc
# %bb.0:
	mmove8.m.x	m0, a0, a1
	ret
.Lfunc_end57:
	.size	mmove8_m_x, .Lfunc_end57-mmove8_m_x
	.cfi_endproc
                                        # -- End function
	.globl	mmove16_m_x                     # -- Begin function mmove16_m_x
	.p2align	2
	.type	mmove16_m_x,@function
mmove16_m_x:                            # @mmove16_m_x
	.cfi_startproc
# %bb.0:
	mmove16.m.x	m0, a0, a1
	ret
.Lfunc_end58:
	.size	mmove16_m_x, .Lfunc_end58-mmove16_m_x
	.cfi_endproc
                                        # -- End function
	.globl	mmove32_m_x                     # -- Begin function mmove32_m_x
	.p2align	2
	.type	mmove32_m_x,@function
mmove32_m_x:                            # @mmove32_m_x
	.cfi_startproc
# %bb.0:
	mmove32.m.x	m0, a0, a1
	ret
.Lfunc_end59:
	.size	mmove32_m_x, .Lfunc_end59-mmove32_m_x
	.cfi_endproc
                                        # -- End function
	.globl	mmove64_m_x                     # -- Begin function mmove64_m_x
	.p2align	2
	.type	mmove64_m_x,@function
mmove64_m_x:                            # @mmove64_m_x
	.cfi_startproc
# %bb.0:
	mmove64.m.x	m0, a0, a1
	ret
.Lfunc_end60:
	.size	mmove64_m_x, .Lfunc_end60-mmove64_m_x
	.cfi_endproc
                                        # -- End function
	.globl	mmove8_x_m                      # -- Begin function mmove8_x_m
	.p2align	2
	.type	mmove8_x_m,@function
mmove8_x_m:                             # @mmove8_x_m
	.cfi_startproc
# %bb.0:
	mmove8.x.m	a0, m0, a0
	ret
.Lfunc_end61:
	.size	mmove8_x_m, .Lfunc_end61-mmove8_x_m
	.cfi_endproc
                                        # -- End function
	.globl	mmove16_x_m                     # -- Begin function mmove16_x_m
	.p2align	2
	.type	mmove16_x_m,@function
mmove16_x_m:                            # @mmove16_x_m
	.cfi_startproc
# %bb.0:
	mmove16.x.m	a0, m0, a0
	ret
.Lfunc_end62:
	.size	mmove16_x_m, .Lfunc_end62-mmove16_x_m
	.cfi_endproc
                                        # -- End function
	.globl	mmove32_x_m                     # -- Begin function mmove32_x_m
	.p2align	2
	.type	mmove32_x_m,@function
mmove32_x_m:                            # @mmove32_x_m
	.cfi_startproc
# %bb.0:
	mmove32.x.m	a0, m0, a0
	ret
.Lfunc_end63:
	.size	mmove32_x_m, .Lfunc_end63-mmove32_x_m
	.cfi_endproc
                                        # -- End function
	.globl	mmove64_x_m                     # -- Begin function mmove64_x_m
	.p2align	2
	.type	mmove64_x_m,@function
mmove64_x_m:                            # @mmove64_x_m
	.cfi_startproc
# %bb.0:
	mmove64.x.m	a0, m0, a0
	ret
.Lfunc_end64:
	.size	mmove64_x_m, .Lfunc_end64-mmove64_x_m
	.cfi_endproc
                                        # -- End function
	.globl	mmul_ew                         # -- Begin function mmul_ew
	.p2align	2
	.type	mmul_ew,@function
mmul_ew:                                # @mmul_ew
	.cfi_startproc
# %bb.0:
	mmul.ew	m0, m1, m2
	ret
.Lfunc_end65:
	.size	mmul_ew, .Lfunc_end65-mmul_ew
	.cfi_endproc
                                        # -- End function
	.globl	mmul_ew_x                       # -- Begin function mmul_ew_x
	.p2align	2
	.type	mmul_ew_x,@function
mmul_ew_x:                              # @mmul_ew_x
	.cfi_startproc
# %bb.0:
	mmul.ew.x	m0, a0, m1
	ret
.Lfunc_end66:
	.size	mmul_ew_x, .Lfunc_end66-mmul_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mmulacc_2d                      # -- Begin function mmulacc_2d
	.p2align	2
	.type	mmulacc_2d,@function
mmulacc_2d:                             # @mmulacc_2d
	.cfi_startproc
# %bb.0:
	mmulacc.2d	acc0, m0, m1
	ret
.Lfunc_end67:
	.size	mmulacc_2d, .Lfunc_end67-mmulacc_2d
	.cfi_endproc
                                        # -- End function
	.globl	mmulacc_ew                      # -- Begin function mmulacc_ew
	.p2align	2
	.type	mmulacc_ew,@function
mmulacc_ew:                             # @mmulacc_ew
	.cfi_startproc
# %bb.0:
	mmulacc.ew	m0, m1, m2
	ret
.Lfunc_end68:
	.size	mmulacc_ew, .Lfunc_end68-mmulacc_ew
	.cfi_endproc
                                        # -- End function
	.globl	mmulacc_ew_x                    # -- Begin function mmulacc_ew_x
	.p2align	2
	.type	mmulacc_ew_x,@function
mmulacc_ew_x:                           # @mmulacc_ew_x
	.cfi_startproc
# %bb.0:
	mmulacc.ew.x	m0, a0, m1
	ret
.Lfunc_end69:
	.size	mmulacc_ew_x, .Lfunc_end69-mmulacc_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mmulaccneg_2d                   # -- Begin function mmulaccneg_2d
	.p2align	2
	.type	mmulaccneg_2d,@function
mmulaccneg_2d:                          # @mmulaccneg_2d
	.cfi_startproc
# %bb.0:
	mmulaccneg.2d	acc0, m0, m1
	ret
.Lfunc_end70:
	.size	mmulaccneg_2d, .Lfunc_end70-mmulaccneg_2d
	.cfi_endproc
                                        # -- End function
	.globl	mmulaccneg_ew                   # -- Begin function mmulaccneg_ew
	.p2align	2
	.type	mmulaccneg_ew,@function
mmulaccneg_ew:                          # @mmulaccneg_ew
	.cfi_startproc
# %bb.0:
	mmulaccneg.ew	m0, m1, m2
	ret
.Lfunc_end71:
	.size	mmulaccneg_ew, .Lfunc_end71-mmulaccneg_ew
	.cfi_endproc
                                        # -- End function
	.globl	mmulaccneg_ew_x                 # -- Begin function mmulaccneg_ew_x
	.p2align	2
	.type	mmulaccneg_ew_x,@function
mmulaccneg_ew_x:                        # @mmulaccneg_ew_x
	.cfi_startproc
# %bb.0:
	mmulaccneg.ew.x	m0, a0, m1
	ret
.Lfunc_end72:
	.size	mmulaccneg_ew_x, .Lfunc_end72-mmulaccneg_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mmuladd_ew                      # -- Begin function mmuladd_ew
	.p2align	2
	.type	mmuladd_ew,@function
mmuladd_ew:                             # @mmuladd_ew
	.cfi_startproc
# %bb.0:
	mmuladd.ew	m0, m1, m2
	ret
.Lfunc_end73:
	.size	mmuladd_ew, .Lfunc_end73-mmuladd_ew
	.cfi_endproc
                                        # -- End function
	.globl	mmuladd_ew_x                    # -- Begin function mmuladd_ew_x
	.p2align	2
	.type	mmuladd_ew_x,@function
mmuladd_ew_x:                           # @mmuladd_ew_x
	.cfi_startproc
# %bb.0:
	mmuladd.ew.x	m0, a0, m1
	ret
.Lfunc_end74:
	.size	mmuladd_ew_x, .Lfunc_end74-mmuladd_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mmulatacc_2d                    # -- Begin function mmulatacc_2d
	.p2align	2
	.type	mmulatacc_2d,@function
mmulatacc_2d:                           # @mmulatacc_2d
	.cfi_startproc
# %bb.0:
	mmulatacc.2d	acc0, m0, m1
	ret
.Lfunc_end75:
	.size	mmulatacc_2d, .Lfunc_end75-mmulatacc_2d
	.cfi_endproc
                                        # -- End function
	.globl	mmulataccneg_2d                 # -- Begin function mmulataccneg_2d
	.p2align	2
	.type	mmulataccneg_2d,@function
mmulataccneg_2d:                        # @mmulataccneg_2d
	.cfi_startproc
# %bb.0:
	mmulataccneg.2d	acc0, m0, m1
	ret
.Lfunc_end76:
	.size	mmulataccneg_2d, .Lfunc_end76-mmulataccneg_2d
	.cfi_endproc
                                        # -- End function
	.globl	mmulbtacc_2d                    # -- Begin function mmulbtacc_2d
	.p2align	2
	.type	mmulbtacc_2d,@function
mmulbtacc_2d:                           # @mmulbtacc_2d
	.cfi_startproc
# %bb.0:
	mmulbtacc.2d	acc0, m0, m1
	ret
.Lfunc_end77:
	.size	mmulbtacc_2d, .Lfunc_end77-mmulbtacc_2d
	.cfi_endproc
                                        # -- End function
	.globl	mmulbtaccneg_2d                 # -- Begin function mmulbtaccneg_2d
	.p2align	2
	.type	mmulbtaccneg_2d,@function
mmulbtaccneg_2d:                        # @mmulbtaccneg_2d
	.cfi_startproc
# %bb.0:
	mmulbtaccneg.2d	acc0, m0, m1
	ret
.Lfunc_end78:
	.size	mmulbtaccneg_2d, .Lfunc_end78-mmulbtaccneg_2d
	.cfi_endproc
                                        # -- End function
	.globl	mmulneg_ew                      # -- Begin function mmulneg_ew
	.p2align	2
	.type	mmulneg_ew,@function
mmulneg_ew:                             # @mmulneg_ew
	.cfi_startproc
# %bb.0:
	mmulneg.ew	m0, m1, m2
	ret
.Lfunc_end79:
	.size	mmulneg_ew, .Lfunc_end79-mmulneg_ew
	.cfi_endproc
                                        # -- End function
	.globl	mmulneg_ew_x                    # -- Begin function mmulneg_ew_x
	.p2align	2
	.type	mmulneg_ew_x,@function
mmulneg_ew_x:                           # @mmulneg_ew_x
	.cfi_startproc
# %bb.0:
	mmulneg.ew.x	m0, a0, m1
	ret
.Lfunc_end80:
	.size	mmulneg_ew_x, .Lfunc_end80-mmulneg_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mmulsub_ew                      # -- Begin function mmulsub_ew
	.p2align	2
	.type	mmulsub_ew,@function
mmulsub_ew:                             # @mmulsub_ew
	.cfi_startproc
# %bb.0:
	mmulsub.ew	m0, m1, m2
	ret
.Lfunc_end81:
	.size	mmulsub_ew, .Lfunc_end81-mmulsub_ew
	.cfi_endproc
                                        # -- End function
	.globl	mmulsub_ew_x                    # -- Begin function mmulsub_ew_x
	.p2align	2
	.type	mmulsub_ew_x,@function
mmulsub_ew_x:                           # @mmulsub_ew_x
	.cfi_startproc
# %bb.0:
	mmulsub.ew.x	m0, a0, m1
	ret
.Lfunc_end82:
	.size	mmulsub_ew_x, .Lfunc_end82-mmulsub_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mor_ew                          # -- Begin function mor_ew
	.p2align	2
	.type	mor_ew,@function
mor_ew:                                 # @mor_ew
	.cfi_startproc
# %bb.0:
	mor.ew	m0, m1, m2
	ret
.Lfunc_end83:
	.size	mor_ew, .Lfunc_end83-mor_ew
	.cfi_endproc
                                        # -- End function
	.globl	mor_ew_x                        # -- Begin function mor_ew_x
	.p2align	2
	.type	mor_ew_x,@function
mor_ew_x:                               # @mor_ew_x
	.cfi_startproc
# %bb.0:
	mor.ew.x	m0, a0, m1
	ret
.Lfunc_end84:
	.size	mor_ew_x, .Lfunc_end84-mor_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mornot_ew                       # -- Begin function mornot_ew
	.p2align	2
	.type	mornot_ew,@function
mornot_ew:                              # @mornot_ew
	.cfi_startproc
# %bb.0:
	mornot.ew	m0, m1, m2
	ret
.Lfunc_end85:
	.size	mornot_ew, .Lfunc_end85-mornot_ew
	.cfi_endproc
                                        # -- End function
	.globl	mornot_ew_x                     # -- Begin function mornot_ew_x
	.p2align	2
	.type	mornot_ew_x,@function
mornot_ew_x:                            # @mornot_ew_x
	.cfi_startproc
# %bb.0:
	mornot.ew.x	m0, a0, m1
	ret
.Lfunc_end86:
	.size	mornot_ew_x, .Lfunc_end86-mornot_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mpack_ew_x                      # -- Begin function mpack_ew_x
	.p2align	2
	.type	mpack_ew_x,@function
mpack_ew_x:                             # @mpack_ew_x
	.cfi_startproc
# %bb.0:
	mpack.ew.x	m0, a0, m1
	ret
.Lfunc_end87:
	.size	mpack_ew_x, .Lfunc_end87-mpack_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mprefixadd_col                  # -- Begin function mprefixadd_col
	.p2align	2
	.type	mprefixadd_col,@function
mprefixadd_col:                         # @mprefixadd_col
	.cfi_startproc
# %bb.0:
	mprefixadd.col	m0, m1
	ret
.Lfunc_end88:
	.size	mprefixadd_col, .Lfunc_end88-mprefixadd_col
	.cfi_endproc
                                        # -- End function
	.globl	mprefixadd_row                  # -- Begin function mprefixadd_row
	.p2align	2
	.type	mprefixadd_row,@function
mprefixadd_row:                         # @mprefixadd_row
	.cfi_startproc
# %bb.0:
	mprefixadd.row	m0, m1
	ret
.Lfunc_end89:
	.size	mprefixadd_row, .Lfunc_end89-mprefixadd_row
	.cfi_endproc
                                        # -- End function
	.globl	mprefixmax_col                  # -- Begin function mprefixmax_col
	.p2align	2
	.type	mprefixmax_col,@function
mprefixmax_col:                         # @mprefixmax_col
	.cfi_startproc
# %bb.0:
	mprefixmax.col	m0, m1
	ret
.Lfunc_end90:
	.size	mprefixmax_col, .Lfunc_end90-mprefixmax_col
	.cfi_endproc
                                        # -- End function
	.globl	mprefixmax_row                  # -- Begin function mprefixmax_row
	.p2align	2
	.type	mprefixmax_row,@function
mprefixmax_row:                         # @mprefixmax_row
	.cfi_startproc
# %bb.0:
	mprefixmax.row	m0, m1
	ret
.Lfunc_end91:
	.size	mprefixmax_row, .Lfunc_end91-mprefixmax_row
	.cfi_endproc
                                        # -- End function
	.globl	mrdexp_ew                       # -- Begin function mrdexp_ew
	.p2align	2
	.type	mrdexp_ew,@function
mrdexp_ew:                              # @mrdexp_ew
	.cfi_startproc
# %bb.0:
	mrdexp.ew	m0, m1, m2
	ret
.Lfunc_end92:
	.size	mrdexp_ew, .Lfunc_end92-mrdexp_ew
	.cfi_endproc
                                        # -- End function
	.globl	mrdexpacc_ew                    # -- Begin function mrdexpacc_ew
	.p2align	2
	.type	mrdexpacc_ew,@function
mrdexpacc_ew:                           # @mrdexpacc_ew
	.cfi_startproc
# %bb.0:
	mrdexpacc.ew	m0, m1, m2
	ret
.Lfunc_end93:
	.size	mrdexpacc_ew, .Lfunc_end93-mrdexpacc_ew
	.cfi_endproc
                                        # -- End function
	.globl	mrec_ew                         # -- Begin function mrec_ew
	.p2align	2
	.type	mrec_ew,@function
mrec_ew:                                # @mrec_ew
	.cfi_startproc
# %bb.0:
	mrec.ew	m0, m1
	ret
.Lfunc_end94:
	.size	mrec_ew, .Lfunc_end94-mrec_ew
	.cfi_endproc
                                        # -- End function
	.globl	mreduceadd_col                  # -- Begin function mreduceadd_col
	.p2align	2
	.type	mreduceadd_col,@function
mreduceadd_col:                         # @mreduceadd_col
	.cfi_startproc
# %bb.0:
	mreduceadd.col	m0, m1
	ret
.Lfunc_end95:
	.size	mreduceadd_col, .Lfunc_end95-mreduceadd_col
	.cfi_endproc
                                        # -- End function
	.globl	mreduceadd_row                  # -- Begin function mreduceadd_row
	.p2align	2
	.type	mreduceadd_row,@function
mreduceadd_row:                         # @mreduceadd_row
	.cfi_startproc
# %bb.0:
	mreduceadd.row	m0, m1
	ret
.Lfunc_end96:
	.size	mreduceadd_row, .Lfunc_end96-mreduceadd_row
	.cfi_endproc
                                        # -- End function
	.globl	mreducemax_col                  # -- Begin function mreducemax_col
	.p2align	2
	.type	mreducemax_col,@function
mreducemax_col:                         # @mreducemax_col
	.cfi_startproc
# %bb.0:
	mreducemax.col	m0, m1
	ret
.Lfunc_end97:
	.size	mreducemax_col, .Lfunc_end97-mreducemax_col
	.cfi_endproc
                                        # -- End function
	.globl	mreducemax_row                  # -- Begin function mreducemax_row
	.p2align	2
	.type	mreducemax_row,@function
mreducemax_row:                         # @mreducemax_row
	.cfi_startproc
# %bb.0:
	mreducemax.row	m0, m1
	ret
.Lfunc_end98:
	.size	mreducemax_row, .Lfunc_end98-mreducemax_row
	.cfi_endproc
                                        # -- End function
	.globl	mreducemin_col                  # -- Begin function mreducemin_col
	.p2align	2
	.type	mreducemin_col,@function
mreducemin_col:                         # @mreducemin_col
	.cfi_startproc
# %bb.0:
	mreducemin.col	m0, m1
	ret
.Lfunc_end99:
	.size	mreducemin_col, .Lfunc_end99-mreducemin_col
	.cfi_endproc
                                        # -- End function
	.globl	mreducemin_row                  # -- Begin function mreducemin_row
	.p2align	2
	.type	mreducemin_row,@function
mreducemin_row:                         # @mreducemin_row
	.cfi_startproc
# %bb.0:
	mreducemin.row	m0, m1
	ret
.Lfunc_end100:
	.size	mreducemin_row, .Lfunc_end100-mreducemin_row
	.cfi_endproc
                                        # -- End function
	.globl	mrowbcast_ew_x                  # -- Begin function mrowbcast_ew_x
	.p2align	2
	.type	mrowbcast_ew_x,@function
mrowbcast_ew_x:                         # @mrowbcast_ew_x
	.cfi_startproc
# %bb.0:
	mrowbcast.ew.x	m0, a0, m1
	ret
.Lfunc_end101:
	.size	mrowbcast_ew_x, .Lfunc_end101-mrowbcast_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mrowgather_ew                   # -- Begin function mrowgather_ew
	.p2align	2
	.type	mrowgather_ew,@function
mrowgather_ew:                          # @mrowgather_ew
	.cfi_startproc
# %bb.0:
	mrowgather.ew	m0, m1, m2
	ret
.Lfunc_end102:
	.size	mrowgather_ew, .Lfunc_end102-mrowgather_ew
	.cfi_endproc
                                        # -- End function
	.globl	mrowid_ew                       # -- Begin function mrowid_ew
	.p2align	2
	.type	mrowid_ew,@function
mrowid_ew:                              # @mrowid_ew
	.cfi_startproc
# %bb.0:
	mrowid.ew	m0
	ret
.Lfunc_end103:
	.size	mrowid_ew, .Lfunc_end103-mrowid_ew
	.cfi_endproc
                                        # -- End function
	.globl	mrowshift_ew_x                  # -- Begin function mrowshift_ew_x
	.p2align	2
	.type	mrowshift_ew_x,@function
mrowshift_ew_x:                         # @mrowshift_ew_x
	.cfi_startproc
# %bb.0:
	mrowshift.ew.x	m0, a0, m1
	ret
.Lfunc_end104:
	.size	mrowshift_ew_x, .Lfunc_end104-mrowshift_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mrowunzip_ew                    # -- Begin function mrowunzip_ew
	.p2align	2
	.type	mrowunzip_ew,@function
mrowunzip_ew:                           # @mrowunzip_ew
	.cfi_startproc
# %bb.0:
	mrowunzip.ew	m0, m1
	ret
.Lfunc_end105:
	.size	mrowunzip_ew, .Lfunc_end105-mrowunzip_ew
	.cfi_endproc
                                        # -- End function
	.globl	mrowzip_ew                      # -- Begin function mrowzip_ew
	.p2align	2
	.type	mrowzip_ew,@function
mrowzip_ew:                             # @mrowzip_ew
	.cfi_startproc
# %bb.0:
	mrowzip.ew	m0, m1
	ret
.Lfunc_end106:
	.size	mrowzip_ew, .Lfunc_end106-mrowzip_ew
	.cfi_endproc
                                        # -- End function
	.globl	mrsqrt_ew                       # -- Begin function mrsqrt_ew
	.p2align	2
	.type	mrsqrt_ew,@function
mrsqrt_ew:                              # @mrsqrt_ew
	.cfi_startproc
# %bb.0:
	mrsqrt.ew	m0, m1
	ret
.Lfunc_end107:
	.size	mrsqrt_ew, .Lfunc_end107-mrsqrt_ew
	.cfi_endproc
                                        # -- End function
	.globl	mrowscatadd_ew                  # -- Begin function mrowscatadd_ew
	.p2align	2
	.type	mrowscatadd_ew,@function
mrowscatadd_ew:                         # @mrowscatadd_ew
	.cfi_startproc
# %bb.0:
	mrowscatadd.ew	m0, m1, m2
	ret
.Lfunc_end108:
	.size	mrowscatadd_ew, .Lfunc_end108-mrowscatadd_ew
	.cfi_endproc
                                        # -- End function
	.globl	mcolscatadd_ew                  # -- Begin function mcolscatadd_ew
	.p2align	2
	.type	mcolscatadd_ew,@function
mcolscatadd_ew:                         # @mcolscatadd_ew
	.cfi_startproc
# %bb.0:
	mcolscatadd.ew	m0, m1, m2
	ret
.Lfunc_end109:
	.size	mcolscatadd_ew, .Lfunc_end109-mcolscatadd_ew
	.cfi_endproc
                                        # -- End function
	.globl	mrowscatmax_ew                  # -- Begin function mrowscatmax_ew
	.p2align	2
	.type	mrowscatmax_ew,@function
mrowscatmax_ew:                         # @mrowscatmax_ew
	.cfi_startproc
# %bb.0:
	mrowscatmax.ew	m0, m1, m2
	ret
.Lfunc_end110:
	.size	mrowscatmax_ew, .Lfunc_end110-mrowscatmax_ew
	.cfi_endproc
                                        # -- End function
	.globl	mcolscatmax_ew                  # -- Begin function mcolscatmax_ew
	.p2align	2
	.type	mcolscatmax_ew,@function
mcolscatmax_ew:                         # @mcolscatmax_ew
	.cfi_startproc
# %bb.0:
	mcolscatmax.ew	m0, m1, m2
	ret
.Lfunc_end111:
	.size	mcolscatmax_ew, .Lfunc_end111-mcolscatmax_ew
	.cfi_endproc
                                        # -- End function
	.globl	mselge_ew                       # -- Begin function mselge_ew
	.p2align	2
	.type	mselge_ew,@function
mselge_ew:                              # @mselge_ew
	.cfi_startproc
# %bb.0:
	mselge.ew	m0, m1, m2
	ret
.Lfunc_end112:
	.size	mselge_ew, .Lfunc_end112-mselge_ew
	.cfi_endproc
                                        # -- End function
	.globl	msellt_ew                       # -- Begin function msellt_ew
	.p2align	2
	.type	msellt_ew,@function
msellt_ew:                              # @msellt_ew
	.cfi_startproc
# %bb.0:
	msellt.ew	m0, m1, m2
	ret
.Lfunc_end113:
	.size	msellt_ew, .Lfunc_end113-msellt_ew
	.cfi_endproc
                                        # -- End function
	.globl	msettyp                         # -- Begin function msettyp
	.p2align	2
	.type	msettyp,@function
msettyp:                                # @msettyp
	.cfi_startproc
# %bb.0:
	msettyp	m0, a0
	ret
.Lfunc_end114:
	.size	msettyp, .Lfunc_end114-msettyp
	.cfi_endproc
                                        # -- End function
	.globl	msin_ew                         # -- Begin function msin_ew
	.p2align	2
	.type	msin_ew,@function
msin_ew:                                # @msin_ew
	.cfi_startproc
# %bb.0:
	msin.ew	m0, m1
	ret
.Lfunc_end115:
	.size	msin_ew, .Lfunc_end115-msin_ew
	.cfi_endproc
                                        # -- End function
	.globl	msll_ew                         # -- Begin function msll_ew
	.p2align	2
	.type	msll_ew,@function
msll_ew:                                # @msll_ew
	.cfi_startproc
# %bb.0:
	msll.ew	m0, m1, m2
	ret
.Lfunc_end116:
	.size	msll_ew, .Lfunc_end116-msll_ew
	.cfi_endproc
                                        # -- End function
	.globl	msll_ew_x                       # -- Begin function msll_ew_x
	.p2align	2
	.type	msll_ew_x,@function
msll_ew_x:                              # @msll_ew_x
	.cfi_startproc
# %bb.0:
	msll.ew.x	m0, a0, m1
	ret
.Lfunc_end117:
	.size	msll_ew_x, .Lfunc_end117-msll_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	msqrt_ew                        # -- Begin function msqrt_ew
	.p2align	2
	.type	msqrt_ew,@function
msqrt_ew:                               # @msqrt_ew
	.cfi_startproc
# %bb.0:
	msqrt.ew	m0, m1
	ret
.Lfunc_end118:
	.size	msqrt_ew, .Lfunc_end118-msqrt_ew
	.cfi_endproc
                                        # -- End function
	.globl	msra_ew                         # -- Begin function msra_ew
	.p2align	2
	.type	msra_ew,@function
msra_ew:                                # @msra_ew
	.cfi_startproc
# %bb.0:
	msra.ew	m0, m1, m2
	ret
.Lfunc_end119:
	.size	msra_ew, .Lfunc_end119-msra_ew
	.cfi_endproc
                                        # -- End function
	.globl	msra_ew_x                       # -- Begin function msra_ew_x
	.p2align	2
	.type	msra_ew_x,@function
msra_ew_x:                              # @msra_ew_x
	.cfi_startproc
# %bb.0:
	msra.ew.x	m0, a0, m1
	ret
.Lfunc_end120:
	.size	msra_ew_x, .Lfunc_end120-msra_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	msrl_ew                         # -- Begin function msrl_ew
	.p2align	2
	.type	msrl_ew,@function
msrl_ew:                                # @msrl_ew
	.cfi_startproc
# %bb.0:
	msrl.ew	m0, m1, m2
	ret
.Lfunc_end121:
	.size	msrl_ew, .Lfunc_end121-msrl_ew
	.cfi_endproc
                                        # -- End function
	.globl	msrl_ew_x                       # -- Begin function msrl_ew_x
	.p2align	2
	.type	msrl_ew_x,@function
msrl_ew_x:                              # @msrl_ew_x
	.cfi_startproc
# %bb.0:
	msrl.ew.x	m0, a0, m1
	ret
.Lfunc_end122:
	.size	msrl_ew_x, .Lfunc_end122-msrl_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mss_1r                          # -- Begin function mss_1r
	.p2align	2
	.type	mss_1r,@function
mss_1r:                                 # @mss_1r
	.cfi_startproc
# %bb.0:
	mss.1r	m0, a0
	ret
.Lfunc_end123:
	.size	mss_1r, .Lfunc_end123-mss_1r
	.cfi_endproc
                                        # -- End function
	.globl	mss_cm                          # -- Begin function mss_cm
	.p2align	2
	.type	mss_cm,@function
mss_cm:                                 # @mss_cm
	.cfi_startproc
# %bb.0:
	mss.cm	m0, a0
	ret
.Lfunc_end124:
	.size	mss_cm, .Lfunc_end124-mss_cm
	.cfi_endproc
                                        # -- End function
	.globl	mss_rm                          # -- Begin function mss_rm
	.p2align	2
	.type	mss_rm,@function
mss_rm:                                 # @mss_rm
	.cfi_startproc
# %bb.0:
	mss.rm	m0, a0
	ret
.Lfunc_end125:
	.size	mss_rm, .Lfunc_end125-mss_rm
	.cfi_endproc
                                        # -- End function
	.globl	mss_st                          # -- Begin function mss_st
	.p2align	2
	.type	mss_st,@function
mss_st:                                 # @mss_st
	.cfi_startproc
# %bb.0:
	mss.st	m0, (a0), a1
	ret
.Lfunc_end126:
	.size	mss_st, .Lfunc_end126-mss_st
	.cfi_endproc
                                        # -- End function
	.globl	mss_tst                         # -- Begin function mss_tst
	.p2align	2
	.type	mss_tst,@function
mss_tst:                                # @mss_tst
	.cfi_startproc
# %bb.0:
	mss.tst	m0, (a0), a1
	ret
.Lfunc_end127:
	.size	mss_tst, .Lfunc_end127-mss_tst
	.cfi_endproc
                                        # -- End function
	.globl	msub_ew                         # -- Begin function msub_ew
	.p2align	2
	.type	msub_ew,@function
msub_ew:                                # @msub_ew
	.cfi_startproc
# %bb.0:
	msub.ew	m0, m1, m2
	ret
.Lfunc_end128:
	.size	msub_ew, .Lfunc_end128-msub_ew
	.cfi_endproc
                                        # -- End function
	.globl	msub_ew_x                       # -- Begin function msub_ew_x
	.p2align	2
	.type	msub_ew_x,@function
msub_ew_x:                              # @msub_ew_x
	.cfi_startproc
# %bb.0:
	msub.ew.x	m0, a0, m1
	ret
.Lfunc_end129:
	.size	msub_ew_x, .Lfunc_end129-msub_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	msublog2_ew                     # -- Begin function msublog2_ew
	.p2align	2
	.type	msublog2_ew,@function
msublog2_ew:                            # @msublog2_ew
	.cfi_startproc
# %bb.0:
	msublog2.ew	m0, m1, m2
	ret
.Lfunc_end130:
	.size	msublog2_ew, .Lfunc_end130-msublog2_ew
	.cfi_endproc
                                        # -- End function
	.globl	msublog2_ew_x                   # -- Begin function msublog2_ew_x
	.p2align	2
	.type	msublog2_ew_x,@function
msublog2_ew_x:                          # @msublog2_ew_x
	.cfi_startproc
# %bb.0:
	msublog2.ew.x	m0, a0, m1
	ret
.Lfunc_end131:
	.size	msublog2_ew_x, .Lfunc_end131-msublog2_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mtanh_ew                        # -- Begin function mtanh_ew
	.p2align	2
	.type	mtanh_ew,@function
mtanh_ew:                               # @mtanh_ew
	.cfi_startproc
# %bb.0:
	mtanh.ew	m0, m1
	ret
.Lfunc_end132:
	.size	mtanh_ew, .Lfunc_end132-mtanh_ew
	.cfi_endproc
                                        # -- End function
	.globl	munpack_ew_x                    # -- Begin function munpack_ew_x
	.p2align	2
	.type	munpack_ew_x,@function
munpack_ew_x:                           # @munpack_ew_x
	.cfi_startproc
# %bb.0:
	munpack.ew.x	m0, a0, m1
	ret
.Lfunc_end133:
	.size	munpack_ew_x, .Lfunc_end133-munpack_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mxor_ew                         # -- Begin function mxor_ew
	.p2align	2
	.type	mxor_ew,@function
mxor_ew:                                # @mxor_ew
	.cfi_startproc
# %bb.0:
	mxor.ew	m0, m1, m2
	ret
.Lfunc_end134:
	.size	mxor_ew, .Lfunc_end134-mxor_ew
	.cfi_endproc
                                        # -- End function
	.globl	mxor_ew_x                       # -- Begin function mxor_ew_x
	.p2align	2
	.type	mxor_ew_x,@function
mxor_ew_x:                              # @mxor_ew_x
	.cfi_startproc
# %bb.0:
	mxor.ew.x	m0, a0, m1
	ret
.Lfunc_end135:
	.size	mxor_ew_x, .Lfunc_end135-mxor_ew_x
	.cfi_endproc
                                        # -- End function
	.globl	mzero_2d_acc                    # -- Begin function mzero_2d_acc
	.p2align	2
	.type	mzero_2d_acc,@function
mzero_2d_acc:                           # @mzero_2d_acc
	.cfi_startproc
# %bb.0:
	mzero.2d.acc	acc0
	ret
.Lfunc_end136:
	.size	mzero_2d_acc, .Lfunc_end136-mzero_2d_acc
	.cfi_endproc
                                        # -- End function
	.globl	mzero_2d_m                      # -- Begin function mzero_2d_m
	.p2align	2
	.type	mzero_2d_m,@function
mzero_2d_m:                             # @mzero_2d_m
	.cfi_startproc
# %bb.0:
	mzero.2d.m	m0
	ret
.Lfunc_end137:
	.size	mzero_2d_m, .Lfunc_end137-mzero_2d_m
	.cfi_endproc
                                        # -- End function
	.globl	mconv_mixed                     # -- Begin function mconv_mixed
	.p2align	2
	.type	mconv_mixed,@function
mconv_mixed:                            # @mconv_mixed
	.cfi_startproc
# %bb.0:
	mconv.ew	m0, m1
	ret
.Lfunc_end138:
	.size	mconv_mixed, .Lfunc_end138-mconv_mixed
	.cfi_endproc
                                        # -- End function
	.globl	mmulacc_mixed                   # -- Begin function mmulacc_mixed
	.p2align	2
	.type	mmulacc_mixed,@function
mmulacc_mixed:                          # @mmulacc_mixed
	.cfi_startproc
# %bb.0:
	mmulacc.2d	acc0, m0, m1
	ret
.Lfunc_end139:
	.size	mmulacc_mixed, .Lfunc_end139-mmulacc_mixed
	.cfi_endproc
                                        # -- End function
	.globl	acquire_i8                      # -- Begin function acquire_i8
	.p2align	2
	.type	acquire_i8,@function
acquire_i8:                             # @acquire_i8
	.cfi_startproc
# %bb.0:
	zext.b	a0, a0
	ame.acquire	a0, a0
	ret
.Lfunc_end140:
	.size	acquire_i8, .Lfunc_end140-acquire_i8
	.cfi_endproc
                                        # -- End function
	.globl	acquire_i16                     # -- Begin function acquire_i16
	.p2align	2
	.type	acquire_i16,@function
acquire_i16:                            # @acquire_i16
	.cfi_startproc
# %bb.0:
	slli	a0, a0, 48
	srli	a0, a0, 48
	ame.acquire	a0, a0
	ret
.Lfunc_end141:
	.size	acquire_i16, .Lfunc_end141-acquire_i16
	.cfi_endproc
                                        # -- End function
	.globl	acquire_i32                     # -- Begin function acquire_i32
	.p2align	2
	.type	acquire_i32,@function
acquire_i32:                            # @acquire_i32
	.cfi_startproc
# %bb.0:
	slli	a0, a0, 32
	srli	a0, a0, 32
	ame.acquire	a0, a0
	ret
.Lfunc_end142:
	.size	acquire_i32, .Lfunc_end142-acquire_i32
	.cfi_endproc
                                        # -- End function
	.section	".note.GNU-stack","",@progbits
