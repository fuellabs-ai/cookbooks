#!/usr/bin/env python3
"""Block Python networking and compare cached-model runs with normal references.

Before running, generate normal references as documented in README.md:
  python find_proof.py examples/devops_engineer --out-dir output/devops_engineer
  python find_proof.py examples/hr_advisor --out-dir output/hr_advisor
The model must already be cached. A missing reference is an error, never an
excuse to generate expected results under the same blocked run.
"""
import argparse,contextlib,hashlib,io,json,os,socket,sys,time
from pathlib import Path


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--reference-dir',type=Path,default=Path('output'))
    ap.add_argument('--out-dir',type=Path,default=Path('output/offline-check'))
    a=ap.parse_args()
    root=Path(__file__).resolve().parent
    os.chdir(root)
    roles=('devops_engineer','hr_advisor')
    for role in roles:
        for name in ('results.csv','report.html'):
            if not (a.reference_dir/role/name).exists():
                ap.error(f'Missing normal reference {a.reference_dir/role/name}. Run the two reference commands in README.md before this check.')
    os.environ['HF_HUB_OFFLINE']='1'
    os.environ['TRANSFORMERS_OFFLINE']='1'
    attempts=[];originals=[]
    def blocker(method):
        def blocked(*args,**kwargs):
            attempts.append({'method':method,'target':repr(args[1] if method.startswith('socket.') and len(args)>1 else args[0] if args else kwargs)})
            raise RuntimeError('network blocked')
        return blocked
    # Include the two required TCP entry points, plus DNS, UDP and alternate connect.
    for obj,names in [(socket.socket,('connect','connect_ex','sendto','sendmsg')),
                      (socket,('create_connection','getaddrinfo','gethostbyname','gethostbyname_ex','gethostbyaddr'))]:
        for name in names:
            if hasattr(obj,name):
                originals.append((obj,name,getattr(obj,name)))
                setattr(obj,name,blocker(('socket.' if obj is socket.socket else '')+name))
    checks=[]
    a.out_dir.mkdir(parents=True,exist_ok=True)
    try:
        import find_proof
        for role in roles:
            out=a.out_dir/role;out.mkdir(exist_ok=True)
            start=time.perf_counter();log=io.StringIO()
            try:
                with contextlib.redirect_stdout(log):
                    code=find_proof.main([str(root/'examples'/role),'--device','cpu','--out-dir',str(out)])
                files={}
                for name in ('results.csv','report.html'):
                    actual=(out/name).read_bytes();expected=(a.reference_dir/role/name).read_bytes()
                    files[name]={'identical':actual==expected,'sha256':hashlib.sha256(actual).hexdigest()}
                checks.append({'role':role,'exit_code':code,'seconds':time.perf_counter()-start,'files':files,'pass':code==0 and all(f['identical'] for f in files.values())})
            except Exception as e:
                checks.append({'role':role,'pass':False,'error':f'{type(e).__name__}: {e}'})
            (out/'terminal.log').write_text(log.getvalue())
    finally:
        for obj,name,value in originals:setattr(obj,name,value)
    result={'passed':len(checks)==2 and all(r['pass'] for r in checks) and not attempts,
            'connection_attempts':len(attempts),'attempts':attempts,'checks':checks,
            'scope':'Python socket connect, create_connection, connect_ex, DNS and datagram entry points blocked in this process; no OS firewall claim.'}
    (a.out_dir/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    return 0 if result['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
