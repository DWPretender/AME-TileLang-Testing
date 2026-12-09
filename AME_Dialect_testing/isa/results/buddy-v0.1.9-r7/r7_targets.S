	.text
	.globl t_mcolgather_ew
t_mcolgather_ew:
	mcolgather.ew	m0, m1, m2
	ret
	.globl t_mcolid_ew
t_mcolid_ew:
	mcolid.ew	m0
	ret
	.globl t_mcolshift_ew_x
t_mcolshift_ew_x:
	mcolshift.ew.x	m0, a0, m1
	ret
	.globl t_mcolunzip_ew
t_mcolunzip_ew:
	mcolunzip.ew	m0, m1
	ret
	.globl t_mcolzip_ew
t_mcolzip_ew:
	mcolzip.ew	m0, m1
	ret
	.globl t_mreduceadd_col
t_mreduceadd_col:
	mreduceadd.col	m0, m1
	ret
	.globl t_mreduceadd_row
t_mreduceadd_row:
	mreduceadd.row	m0, m1
	ret
	.globl t_mreducemax_col
t_mreducemax_col:
	mreducemax.col	m0, m1
	ret
	.globl t_mreducemax_row
t_mreducemax_row:
	mreducemax.row	m0, m1
	ret
	.globl t_mreducemin_col
t_mreducemin_col:
	mreducemin.col	m0, m1
	ret
	.globl t_mreducemin_row
t_mreducemin_row:
	mreducemin.row	m0, m1
	ret
	.globl t_mrowgather_ew
t_mrowgather_ew:
	mrowgather.ew	m0, m1, m2
	ret
	.globl t_mrowid_ew
t_mrowid_ew:
	mrowid.ew	m0
	ret
	.globl t_mrowshift_ew_x
t_mrowshift_ew_x:
	mrowshift.ew.x	m0, a0, m1
	ret
	.globl t_mrowunzip_ew
t_mrowunzip_ew:
	mrowunzip.ew	m0, m1
	ret
	.globl t_mrowzip_ew
t_mrowzip_ew:
	mrowzip.ew	m0, m1
	ret
	.globl t_mrowscatadd_ew
t_mrowscatadd_ew:
	mrowscatadd.ew	m0, m1, m2
	ret
	.globl t_mcolscatadd_ew
t_mcolscatadd_ew:
	mcolscatadd.ew	m0, m1, m2
	ret
	.globl t_mrowscatmax_ew
t_mrowscatmax_ew:
	mrowscatmax.ew	m0, m1, m2
	ret
	.globl t_mcolscatmax_ew
t_mcolscatmax_ew:
	mcolscatmax.ew	m0, m1, m2
	ret
