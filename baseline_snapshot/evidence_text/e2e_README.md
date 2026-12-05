=== 端到端验证 (2026-12-03) ===
Buddy-MLIR v0.1.9 (20d3a10) → RuyiAI-Stack/llvm-project 542365c9 (XAME) → AME_gem5 6677b2c8

流水线:
  buddy-opt ame-matmul-4x4.mlir --lower-ame --convert-func-to-llvm --reconcile-unrealized-casts
  buddy-translate --buddy-to-llvmir → ame-matmul.ll  (无 target triple/datalayout)
  ruyi clang --target=riscv64 -march=rv64gc_xame -Xclang -target-feature -Xclang +xame-gem5 -O2 -c ame-matmul.ll
  ruyi clang ... crt0.S runtime.c main.c ame_run.S ame-matmul-ruyi.o -fuse-ld=lld -Wl,-T,link.ld
  gem5.opt example/ame_config.py --cpu minor --mem-size 128MiB --cmd ame-matmul.elf

结果: gem5 退出码 0 (guest main 返回 0 = C += A*B 数值全部正确)
反向验证: main 强制 return 1 → gem5 退出码 1 (退出码确实来自 guest)
两后端对比: ame_matmul 的 11 条 XAME 指令机器码逐字一致 (唯一差异 ret 的 c.ret vs jalr 编码形式)

关键参数约束:
  - xame 是 RISCVExtension, 必须走 -march=rv64gc_xame; 用 -Xclang -target-feature -Xclang +xame 会导致 backend fatal 'ZTT matrix values require xame'
  - xame-gem5 是 profile SubtargetFeature, 走 -Xclang -target-feature -Xclang +xame-gem5
  - 旧参数 -march=rv64gcv_boscztt / -mboscztt-profile=ame-gem5 在新版不存在
