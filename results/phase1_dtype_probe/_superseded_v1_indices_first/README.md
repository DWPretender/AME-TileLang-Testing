# Superseded Phase-1 probe set (v1, scatter operands in the wrong order)

Kept unchanged as the evidence for finding F-01 in `records/01_spec_and_dtype_review.md`.

The v1 probes were generated with the scatter op operands in the order
`(dst, indices, values)`, copied from the historical hand-written probes
`baseline_snapshot/handwritten_mlir/6.113..6.116`.  The Buddy lowering maps the
MLIR operands positionally onto (md, ms1, ms2), so in v1 the FP values operand
landed in ms2, which the spec designates as the integer index operand.

Consequences, all reproduced from these files:

* `gem5/full/out/gem5.tsv`   - scatter x f32 shows `amestatus.UN = 1`.  This is the
  model correctly rejecting an FP index operand, not a model defect.
* `gem5/bisect/`             - the attribution experiment that isolated the cause to
  the values/index binding.
* `run/` and `mlir/`         - compile-stage results.  Compile stages are type-agnostic
  for this swap, so v2 reproduces them; they were re-run rather than reused.

Do not cite these files for scatter dtype status.  Use `../run/` and
`../gem5/full/` (v2) instead.
