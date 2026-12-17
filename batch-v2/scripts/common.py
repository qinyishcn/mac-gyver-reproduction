import os,sys,time,json,subprocess as sp,re,shutil,contextlib,traceback,fcntl,shlex
from pathlib import Path
B=Path(__file__).resolve().parents[1]
os.chdir(B)
E=B/'MAC-Gyver/mg-lab'
os.environ.update(DOCKER_CONFIG=str(B/'tools'),MACEMU_RESULTS_DIR=str(B/'logs'))
def cmd(*args,log=None,timeout=150):
 r=sp.run(args,stdout=log or sp.PIPE,stderr=sp.STDOUT,timeout=timeout,text=True)
 if r.returncode:raise RuntimeError((args,r.returncode,(r.stdout or '')[-500:]))
 return r.stdout
def save(f,x):Path(f).write_text(json.dumps(x,indent=2)+'\n')
def live():return cmd('docker','ps','-aq','--filter','label=com.docker.compose.project=mgexp').strip()
def control(seq,pred=-2,tw=0,n=1,pol=0):
 f=E/'control.tmp'; f.write_text(f'{seq} {pred} {tw} {n} {pol}\n');f.replace(E/'control')
def config(n,profile,rep,out):
 ispro=profile=='pro'
 name=f'batch-{profile}-{n}-{rep}'
 dest=E/'scenarios'/name
 dest.mkdir(exist_ok=True)
 src=E/'scenarios'/('static-auguste-1-80' if ispro else 'static-pf-1-80')
 g=(src/'gnb.yaml').read_text()
 if ispro:g=g.replace('    ul_min_mcs:', '    min_grant_prb: 10\n    ul_min_mcs:')
 loss=110 if profile=='paper110' else 80 if ispro else 96
 seed=0xCD100001+rep*1009
 hz=[0 if ispro else 0.5]*n
 if profile.startswith('paper'):hz=[.5,6.48,.5,16.2]*8
 if profile.startswith('mix'):
  m=int(profile[3:]);hz=[16.2 if i%4<m//8 else .5 for i in range(n)]
 if profile in ('v1','v2','v5','levy'):hz=[{'v1':3.24,'v2':6.48,'v5':16.2,'levy':16.2}[profile]]*n
 c=(src/'channel.yaml').read_text()
 c=f'#@ ues: {n}\n#@ mode: throughput\n'+c[c.index('gnb:'):c.index('fading_profiles:')].replace('fixed_db: 80',f'fixed_db: {loss}')+'fading_profiles:\n'
 u='radio_profiles:\n  em9293:\n    bler_floor: 1.2e-5\n    pucch_dtx_window_ns: 475\n    pucch_dtx_sigma_ns: 140\nues:\n'
 for j,h in enumerate(sorted(set(hz))):
  c+=f"  f{j}:\n    type: cdl\n    cdl_profile: {'C' if ispro else 'B'}\n    delay_spread_ns: {30 if ispro else 300}\n    channel_seed: {seed}\n    doppler_hz: {h}\n"
  if profile=='levy':c+='    intermittent: true\n    pause_beta: 0.8\n    pause_min_s: 30\n    pause_max_s: 300\n    move_mean_s: 60\n    pause_doppler_hz: 0.5\n'
  u+=f'  - ue_ids: {[i for i,x in enumerate(hz) if x==h]}\n    radio_profile: em9293\n    pathloss_model: near_cell\n    fading_profile: f{j}\n'
 for f,s in [('channel.yaml',c+u),('gnb.yaml',g)]:
  (dest/f).write_text(s);(out/f).write_text(s)
 save(out/'scenario.json',dict(n=n,profile=profile,seed=seed,rep=rep,hz=hz,loss=loss))
 return name
@contextlib.contextmanager
def network(n,profile,rep,out):
 fd=open(B/'.serial','w');fcntl.flock(fd,fcntl.LOCK_EX)
 assert (B/'raw_data/smoke/PASS').is_file() and not live()
 assert (B/'.batch-copy').exists()
 name=config(n,profile,rep,out)
 (E/"usercount").write_text(str(n))
 control(0,-1 if profile=='pro' else -2)
 (out/'command.txt').write_text(f'python3 scripts/{"proactive" if profile=="pro" else "frequency"}.py {n if profile=="pro" else profile} {rep}\n')
 (E/'events').unlink(missing_ok=True)
 try:
  with (out/'start.log').open('w') as f:cmd(E/'run.sh','up',name,log=f)
  iptxt=cmd('docker','exec','mg-gnb','ip','-4','-o','addr')
  (out/'interfaces.log').write_text(iptxt)
  ips=[re.search(fr'oaitun_ue{i+1}\s+inet (\S+)/',iptxt)[1] for i in range(n)]
  assert len(set(ips))==n
  routes='; '.join(f'ip rule add from {ip}/32 table {100+i}; ip route replace default dev oaitun_ue{i+1} table {100+i}; ip route get 10.72.0.135 from {ip}' for i,ip in enumerate(ips))
  (out/'routes.log').write_text(cmd('docker','exec','mg-gnb','bash','-ec',routes))
  for host in ['mg-gnb','mg-ext-dn']:cmd('docker','cp',str(B/'scripts/traffic.py'),host+':/tmp/traffic.py')
  yield ips
 finally:
  time.sleep(.16)
  with (out/'gnb.log').open('w') as f:sp.run(['docker','logs','mg-gnb'],stdout=f,stderr=sp.STDOUT)
  if (E/'events').exists():shutil.copyfile(E/'events',out/'events')
  with (out/'stop.log').open('w') as f:cmd(E/'run.sh','down',log=f,timeout=70)
  assert not live()
  (out/'stopped').touch()
  fd.close()
def directory(name):
 d=B/'raw_data'/name
 if (d/'PASS').exists():return None
 if d.exists():d.rename(d.with_name('failed-'+d.name+'-'+str(int(time.time()))))
 d.mkdir()
 return d
def task(host,args,f):
 return sp.Popen(['docker','exec',host,'python3','/tmp/traffic.py',*map(str,args)],stdout=f.open('w'),stderr=f.with_suffix('.err').open('w'))
def waitfor(t):
 time.sleep(max(0,t-time.time()))
def check(p,t=10):assert p.wait(timeout=t)==0,p.args

