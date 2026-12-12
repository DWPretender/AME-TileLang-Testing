#!/usr/bin/env python3
import argparse,csv,hashlib,itertools,json,os,random,shlex,subprocess,sys,time
from pathlib import Path

P=Path.cwd().resolve()
R=P/'AME_Dialect_testing/R7_Composition_Probes'

# 固定工具链版本
BB=Path('/home/dw/AME_Dialect_env/buddy-v0.1.9/bin')
G=Path('/home/dw/AME_gem5-ztt')
AB=G/'toolchain/install/bin'

os.environ.update(
    BUDDY_BIN=str(BB),
    AME_GEM5=str(G),
    CLANG=str(AB/'clang'),
    LLVM_OBJDUMP=str(AB/'llvm-objdump'),
    GEM5_BIN=str(G/'build/RISCV/gem5.opt')
)

sys.path[:0]=[
    str(R/'scripts'),
    str(P/'scripts'),
    str(P/'src/reference')
]

import run_composition_suite as CS
import ruyi_acceptance_config as RC
from compare_backends import compare_functions

OPS=(
    'mcolzip.ew',
    'mcolunzip.ew',
    'mrowzip.ew',
    'mrowunzip.ew'
)

def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''):
            h.update(b)
    return h.hexdigest()

def run(argv,log,timeout=120):
    argv=list(map(str,argv))
    log.parent.mkdir(parents=True,exist_ok=True)
    with log.open('w') as f:
        f.write('$ '+shlex.join(argv)+'\n\n')
        f.flush()
        try:
            return subprocess.run(
                argv,cwd=P,stdout=f,
                stderr=subprocess.STDOUT,
                timeout=timeout
            ).returncode
        except subprocess.TimeoutExpired:
            f.write('\nTIMEOUT\n')
            return 124

def inputs(seed):
    r=random.Random(seed)
    return {
        k:[r.randint(-(1<<31),(1<<31)-1) for _ in range(16)]
        for k in ('A','B')
    }

def mlir(cid,seq):
    fn='probe_'+cid.lower().replace('-','_')
    L=[
        '!m = !llvm.target<"riscv.ztt.matrix", i32, 4, 4>',
        '!pair = !llvm.struct<(!m, !m)>',
        '',
        'module {',
        f'  func.func @{fn}(%in0_ptr: !llvm.ptr, %in1_ptr: !llvm.ptr, %out0_ptr: !llvm.ptr, %out1_ptr: !llvm.ptr) {{',
        '    %signed_i32 = arith.constant 1073741856 : i64',
        '    %a_undef = llvm.mlir.undef : !m',
        '    %a_typed = ame.msettyp %a_undef, %signed_i32 : (!m, i64) -> !m',
        '    %a = ame.mls.rm %a_typed, %in0_ptr : (!m, !llvm.ptr) -> !m',
        '    %b_undef = llvm.mlir.undef : !m',
        '    %b_typed = ame.msettyp %b_undef, %signed_i32 : (!m, i64) -> !m',
        '    %b = ame.mls.rm %b_typed, %in1_ptr : (!m, !llvm.ptr) -> !m'
    ]

    a,b='%a','%b'

    for i,op in enumerate(seq):
        pair,x,y=f'%pair_{i}',f'%left_{i}',f'%right_{i}'
        L += [
            f'    {pair} = ame.{op} {a}, {b} : (!m, !m) -> !pair',
            f'    {x} = llvm.extractvalue {pair}[0] : !pair',
            f'    {y} = llvm.extractvalue {pair}[1] : !pair'
        ]
        a,b=x,y

    L += [
        f'    ame.mss.rm {a}, %out0_ptr : (!m, !llvm.ptr) -> ()',
        f'    ame.mss.rm {b}, %out1_ptr : (!m, !llvm.ptr) -> ()',
        '    return',
        '  }',
        '}'
    ]

    return '\n'.join(L)+'\n'

def generate(ts,lo,hi,seed,limit):
    cr=R/'cases/generated'/ts
    mr=R/'mlir/generated'/ts
    cr.mkdir(parents=True)
    mr.mkdir(parents=True)

    entries=[]
    n=0

    for length in range(lo,hi+1):
        for seq in itertools.product(OPS,repeat=length):
            n+=1
            if limit and n>limit:
                break

            cid=f'R7-COMBO-AUTO-L{length}-{n:04d}'
            case={
                'case_id':cid,
                'description':'Generated ordered zip/unzip composition',
                'dtype':'i32',
                'shape':[4,4],
                'instruction_sequence':list(seq),
                'seed':seed+n,
                'inputs':inputs(seed+n)
            }

            cp=cr/f'{cid}.json'
            mp=mr/f'{cid}.mlir'

            cp.write_text(json.dumps(case,indent=2)+'\n')
            mp.write_text(mlir(cid,seq))

            entries.append({
                'case_id':cid,
                'case_json':str(cp.relative_to(R)),
                'mlir':str(mp.relative_to(R)),
                'outputs':['A','B']
            })

        if limit and n>=limit:
            break

    manifest=R/'cases'/f'manifest_auto_{ts}.json'
    manifest.write_text(json.dumps({
        'generated_at':ts,
        'seed':seed,
        'instruction_set':OPS,
        'length_range':[lo,hi],
        'case_count':len(entries),
        'cases':entries
    },indent=2)+'\n')

    return entries,manifest

def ruyi(out,ins):
    ll=out/'lowering/buddy.ll'
    check=out/'check.c'
    d=out/'ruyi'
    d.mkdir(parents=True,exist_ok=True)

    res={
        'status':'FAIL',
        'failed_stage':None,
        'stages':{},
        'gem5_backend':'Ruyi-LLVM CONFIG_B FULL_NEW_RUYI_XAME'
    }

    if not ll.is_file() or not check.is_file():
        return {
            'status':'SKIP',
            'failed_stage':'NO_SHARED_IR_OR_CHECK_C'
        },None

    cmds,obj,elf=RC.commands('B',ll,out,d)

    for stage,argv in cmds:
        rc=run(argv,d/f'{stage}.log',RC.TOOL_TIMEOUT_S)
        res['stages'][stage]=rc

        if rc:
            res.update(
                failed_stage=stage,
                error=f'{stage} exited {rc}'
            )
            return res,obj

    res.update(
        ruyi_object_sha256=sha(obj),
        shared_buddy_ll_sha256=sha(ll)
    )

    m5=d/'m5out'
    log=d/'gem5.log'

    rc=run(
        RC.gem5_command(elf,m5),
        log,
        RC.GEM5_TIMEOUT_S
    )

    res['stages']['gem5']=rc
    res['gem5_rc']=rc

    txt=log.read_text(errors='replace') if log.exists() else ''

    if rc:
        res.update(failed_stage='GEM5',error=f'gem5 exited {rc}')
        return res,obj

    if 'PASS case' not in txt:
        res.update(failed_stage='GUEST_CHECK',error='missing PASS case')
        return res,obj

    if ('ADP_Stopped_ApplicationExit' not in txt or
        'N=4 UDS=32 owner=0 MS=1' not in txt):
        res.update(
            failed_stage='GUEST_EXIT_OR_PROFILE',
            error='unexpected guest exit/profile'
        )
        return res,obj

    try:
        CS.verify_trace(m5/'exec.log',ins)
    except Exception as e:
        res.update(failed_stage='TRACE',error=str(e))
        return res,obj

    res.update(
        status='PASS',
        oracle_status='PASS: guest matched Python-generated expected arrays'
    )

    return res,obj

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--min-len',type=int,default=2)
    ap.add_argument('--max-len',type=int,default=4)
    ap.add_argument('--seed',type=int,default=20261211)
    ap.add_argument('--limit',type=int,default=0)
    a=ap.parse_args()

    if a.min_len<2 or a.max_len<a.min_len or a.max_len>6:
        ap.error('require 2 <= min-len <= max-len <= 6')

    required=[
        BB/'buddy-opt',
        BB/'buddy-translate',
        BB/'buddy-llc',
        AB/'clang',
        AB/'llvm-objdump',
        G/'build/RISCV/gem5.opt',
        RC.CONFIGS['B']['driver'],
        RC.CONFIGS['B']['ld_path'],
        RC.GEM5_CONFIG,
        *RC.GLUE_SOURCES,
        RC.LINK_LD,
        P/'src/reference/ame_model.py'
    ]

    missing=[str(x) for x in required if not Path(x).exists()]
    if missing:
        raise SystemExit('Missing required tools/files:\n'+'\n'.join(missing))

    ts=time.strftime('%Y%m%dT%H%M%S')
    entries,manifest=generate(
        ts,a.min_len,a.max_len,a.seed,a.limit
    )

    total=len(entries)
    report=R/'results'/ts
    report.mkdir(parents=True)

    env={
        'buddy':'Buddy v0.1.9',
        'buddy_bin':str(BB),
        'ame_clang':str(AB/'clang'),
        'ruyi':'FULL_NEW_RUYI_XAME CONFIG_B',
        'ruyi_clang':str(RC.CONFIGS['B']['driver']),
        'ruyi_ld':str(RC.CONFIGS['B']['ld_path']),
        'gem5':str(G/'build/RISCV/gem5.opt'),
        'manifest':str(manifest.relative_to(P)),
        'cases':total,
        'length_range':[a.min_len,a.max_len],
        'seed':a.seed
    }

    (report/'environment.json').write_text(
        json.dumps(env,indent=2)+'\n'
    )

    print(
        f'R7 dual-backend composition batch: {total} cases\n'
        f'Manifest: {manifest}',
        flush=True
    )

    rows=[]
    start=time.monotonic()

    for i,e in enumerate(entries,1):
        cid=e['case_id']
        out=report/cid

        print(f'\n[{i}/{total}] {cid}',flush=True)

        try:
            b=CS.run_case(e,ts)
        except Exception as x:
            b={
                'status':'FAIL',
                'failed_stage':'BUDDY_RUNNER',
                'error':str(x)
            }

        case=json.loads((R/e['case_json']).read_text())
        ins=case['instruction_sequence']

        r,ro=ruyi(out,ins)

        cmp={
            'verdict':'NOT_AVAILABLE',
            'detail':'missing object'
        }

        bo=out/'probe.o'

        if bo.is_file() and ro and Path(ro).is_file():
            try:
                v,d=compare_functions(bo,ro)
                cmp={
                    'verdict':v,
                    'detail':d,
                    'buddy_object_sha256':sha(bo),
                    'ruyi_object_sha256':sha(ro),
                    'shared_llvm_ir_sha256':sha(out/'lowering/buddy.ll')
                }
            except Exception as x:
                cmp={'verdict':'ERROR','detail':str(x)}

        both=b.get('status')=='PASS' and r.get('status')=='PASS'

        row={
            'case_id':cid,
            'instruction_sequence':' -> '.join(ins),
            'buddy_status':b.get('status','UNKNOWN'),
            'buddy_failed_stage':b.get('failed_stage'),
            'ruyi_status':r.get('status','UNKNOWN'),
            'ruyi_failed_stage':r.get('failed_stage'),
            'code_verdict':cmp['verdict'],
            'code_detail':cmp['detail'],
            'functional_status':'PASS_BOTH_BACKENDS' if both else 'FAIL_OR_INCOMPLETE'
        }

        rows.append(row)

        out.mkdir(parents=True,exist_ok=True)

        (out/'ruyi_result.json').write_text(
            json.dumps(r,indent=2)+'\n'
        )
        (out/'backend_compare.json').write_text(
            json.dumps(cmp,indent=2)+'\n'
        )

        rp=out/'result.json'
        prior=json.loads(rp.read_text()) if rp.exists() else b

        prior['dual_backend']={
            'buddy':b,
            'ruyi':r,
            'comparison':cmp,
            'functional_status':row['functional_status']
        }

        rp.write_text(json.dumps(prior,indent=2)+'\n')

        elapsed=time.monotonic()-start
        eta=(total-i)*(elapsed/i)

        print(
            f"[PROGRESS] {i}/{total} "
            f"Buddy={row['buddy_status']} "
            f"Ruyi={row['ruyi_status']} "
            f"code={cmp['verdict']} "
            f"ETA~{eta/60:.1f} min",
            flush=True
        )

    (report/'summary.json').write_text(
        json.dumps(rows,indent=2)+'\n'
    )

    with (report/'summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(
            f,
            fieldnames=list(rows[0]) if rows else ['case_id']
        )
        w.writeheader()
        w.writerows(rows)

    stats={
        'total':total,
        'both_backends_pass':sum(
            x['functional_status']=='PASS_BOTH_BACKENDS' for x in rows
        ),
        'buddy_pass':sum(x['buddy_status']=='PASS' for x in rows),
        'ruyi_pass':sum(x['ruyi_status']=='PASS' for x in rows),
        'code_identical':sum(x['code_verdict']=='IDENTICAL' for x in rows),
        'code_different':sum(
            x['code_verdict'] not in ('IDENTICAL','NOT_AVAILABLE','ERROR')
            for x in rows
        ),
        'comparison_errors':sum(x['code_verdict']=='ERROR' for x in rows),
        'elapsed_seconds':round(time.monotonic()-start,2),
        'report':str(report.relative_to(P))
    }

    (report/'summary_stats.json').write_text(
        json.dumps(stats,indent=2)+'\n'
    )

    print(
        '\n========== FINAL SUMMARY ==========\n'
        +json.dumps(stats,indent=2),
        flush=True
    )

    sys.exit(
        0 if stats['both_backends_pass']==total
        and stats['comparison_errors']==0 else 1
    )

if __name__=='__main__':
    main()
