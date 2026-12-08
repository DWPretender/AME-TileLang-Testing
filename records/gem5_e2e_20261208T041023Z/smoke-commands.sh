export BUDDY_BIN=/home/dw/AME_Dialect_env/buddy-v0.1.9/bin
export RUYI_NEW_BIN=/home/dw/AME_Dialect_env/ruyi-xame/build/bin
export RUYI_OLD_BIN=/home/dw/AME_gem5-ztt/toolchain/install/bin
export GEM5_BIN=/home/dw/AME_gem5-ztt/build/RISCV/gem5.opt
export GEM5_CONFIG=/home/dw/AME_gem5-ztt/example/ame_config.py
export RUNTIME_GLUE_DIR=/home/dw/AME_gem5-ztt/example/common
export ISA_DIR=/home/dw/AME_Dialect_testing/isa
scripts/run_dual_backend.sh /home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z-smoke-dual /home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z/smoke/mlir 
scripts/run_ruyi_gem5.sh /home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z-smoke-ruyi-R7-mcolgather_ew-i32.neg_idxdt_i16 /home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z-smoke-dual/cases/R7-mcolgather_ew-i32.neg_idxdt_i16/buddy.ll /home/dw/AME_Dialect_verification_v2/tests/phase2/cases/gather_id_shift/R7-mcolgather_ew-i32.neg_idxdt_i16 
scripts/run_ruyi_gem5.sh /home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z-smoke-ruyi-R7-mcolshift_ew_x-i32.random0 /home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z-smoke-dual/cases/R7-mcolshift_ew_x-i32.random0/buddy.ll /home/dw/AME_Dialect_verification_v2/tests/phase2/cases/gather_id_shift/R7-mcolshift_ew_x-i32.random0 
scripts/run_ruyi_gem5.sh /home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z-smoke-ruyi-R7P4-mreduceadd_col-bf16.all_negative /home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z-smoke-dual/cases/R7P4-mreduceadd_col-bf16.all_negative/buddy.ll /home/dw/AME_Dialect_verification_v2/tests/dtype/stress_v1/cases/reduction/R7P4-mreduceadd_col-bf16.all_negative 
scripts/compare_backend_objects.sh /home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z-smoke-compare /home/dw/AME_Dialect_verification_v2/results/r7-e2e-20261208T041023Z-smoke-dual/cases/R7-mcolshift_ew_x-i32.random0 
