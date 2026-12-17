from common import *
profile=sys.argv[1];rep=int(sys.argv[2])
out=directory(f'f-{profile}-{rep}')
if not out:sys.exit()
with network(32,profile,rep,out) as ips:
 a=time.time()+1.1
 turns=6 if profile=='levy' else 2
 order=[(i+rep)%3 for i in range(3)]
 seq=(order+order[::-1])*(turns//2)
 t=a+4;b=t+len(seq)*4+.1
 sch=[dict(seq=j+1,pol=pol,start=t+4*j+1,end=t+4*j+4) for j,pol in enumerate(seq)]
 save(out/'windows.json',sch)
 rx=task('mg-ext-dn',['receive',','.join(ips),a,b],out/'recv.log')
 tx=task('mg-gnb',['send',','.join(ips),a,b],out/'send.log')
 for x in sch:
  waitfor(x['start']-1)
  control(x['seq'],pol=x['pol'])
 waitfor(b);check(rx);check(tx)
g=(out/'gnb.log').read_text();ev=(out/'events').read_text()
assert 'Received NGSetupResponse' in g and '\nS ' in ev and '\nG ' in ev
assert 'freqsel_dp' in ev and 'freqsel_refined' in ev
assert len(set(r.split()[1] for r in (out/'recv.log').read_text().splitlines()))==32
(out/'CAPTURED').touch()
print('captured',profile,rep,flush=True)

