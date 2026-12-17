"""Recompute application KPIs and MAC counters using only the evidence directory."""
import re,sys,csv,tarfile,math
from pathlib import Path
base=Path(sys.argv[1] if len(sys.argv)>1 else 'evidence')
out=Path(sys.argv[2] if len(sys.argv)>2 else 'data')
out.mkdir(exist_ok=True,parents=True)
def save(name,rows):
    if not rows:return
    with (out/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
def pct(values,p):
    x=sorted(values)
    i=(len(x)-1)*p
    return round(x[int(i)]+(i-int(i))*(x[math.ceil(i)]-x[int(i)]),4)
def tod(t):
    h,m,s=t.split(':')
    return int(h)*3600+int(m)*60+float(s)
def rx(d,direction,start,end):
    rates={}; delays=[]; sec=[0]*round(end-start)
    with tarfile.open(d/(direction+'.tgz')) as f:
        for file in f:
            m=re.search(r'ue_(\d+)_'+direction+r'_recv.log$',file.name)
            if not m:continue
            total=0
            for line in f.extractfile(file):
                if b' RECV ' not in line:continue
                line=line.decode()
                ts=tod(line.split()[0])
                dt=(ts-start%86400+43200)%86400-43200
                if not 0<=dt<end-start:continue
                size=int(re.search(r'size>(\d+)',line)[1])
                total+=size
                sec[int(dt)]+=size
                delays.append(1000*((ts-tod(re.search(r'sent>(\S+)',line)[1])+43200)%86400-43200))
            rates[int(m[1])]=total*8/(end-start)/1e6
    return rates,delays,sec
rows=[]; rtts=[]; rates=[]; devices=[]
for d in sorted(base.iterdir()):
    if not d.is_dir() or not (d/'window.txt').exists(): continue
    start,end=map(float,(d/'window.txt').read_text().split())
    log=(d/'scheduler.log').read_text()
    points=[list(map(float,m.split())) for m in re.findall(r'MGSTAT (\d+\.\d+(?: \d+){8})',log)]
    near=lambda t:min(points,key=lambda p:abs(p[0]-t))
    a,b=near(start),near(end)
    assert abs(a[0]-start)<0.22 and abs(b[0]-end)<0.22,d
    dur,grants,requests,symbols,fixed,refined,srs,ulrb,dlrb=[j-i for i,j in zip(a,b)]
    assert dur>0 and grants>0 and ulrb>=0,d
    profile,policy,n,loss=d.name.split('-')[:4]
    kind='icmp' if (d/'ping.log').exists() else 'udp'
    marks=list(re.finditer(r'MGSTAT (\d+\.\d+(?: \d+){8})',log))
    left,right=marks[points.index(a)].start(),marks[points.index(b)].start()
    segment=log[left:right]
    late=[int(u) for u in re.findall(r'late by (\d+) us',segment)]
    key=policy
    tw=last_n=''
    if policy=='auguste':
        cfg=(d/'auguste.txt').read_text()
        tw=int(re.search(r'AUGUSTE_TOLERANCE_PERIODS (\d+)',cfg)[1])
        last_n=int(re.search(r'AUGUSTE_LAST_N_SLOTS (\d+)',cfg)[1])
        assert 'AUGUSTE_ENABLE_FALLBACK 0' in cfg
    assert 'ul_rb_alloc policy: '+dict(pf='proportional_fair',auguste='proportional_fair',fixed='freqsel_dp',refined='freqsel_refined')[policy] in log
    if policy=='auguste':
        assert 'learner ready' in log and requests and 'ul_candidate_request policy: auguste' in log
        assert log.index('learner ready')<left
    if policy=='fixed':assert fixed and srs,d
    if policy=='refined':assert refined and srs,d
    row=dict(run=d.name,kind=kind,policy=key,tw=tw,last_n=last_n,ues=int(n),loss_db=int(loss),sample_s=round(dur,4),
             new_grants=int(grants),dapp_flagged=int(requests),with_srs=int(srs),fixed_attempts=int(fixed),refined_attempts=int(refined),
             ul_prb_slots=int(ulrb),dl_prb_slots=int(dlrb),new_ul_prb_symbols=int(symbols),
             ul_prb_slot_pct=round(100*ulrb/(dur*600*106),3),new_ul_symbol_pct=round(100*symbols/(dur*200*32*106),3),
             new_grants_per_s=round(grants/dur,2),ul_failures_log=log.count('Detected UL Failure'),rlf_log=log.count('RLF detected'),
             freezes_log=log.count('freeze: slot'),ul_failures_window=segment.count('Detected UL Failure'),rlf_window=segment.count('RLF detected'),late_slots=len(late),late_pct=round(100*len(late)/(dur*2000),3),worst_late_us=max(late,default=0),received='',sent='',rtt_p50_ms='',rtt_p90_ms='',rtt_p99_ms='',rtt_mean_ms='',
             ul_mbps='',dl_mbps='',ul_owd_p50_ms='',ul_owd_p95_ms='',ul_active='',dl_active='',jain_ul='')
    if kind=='icmp':
        raw=(d/'ping.log').read_text()
        samples=re.findall(r'icmp_seq=(\d+).*?time=([\d.]+) ms',raw)
        x=[float(v) for _,v in samples]
        sent,received=map(int,re.search(r'(\d+) packets transmitted, (\d+) received',raw).groups())
        assert len(x)==received
        row.update(received=received,sent=sent,rtt_p50_ms=pct(x,.5),rtt_p90_ms=pct(x,.9),rtt_p99_ms=pct(x,.99),rtt_mean_ms=float(re.search(r'mdev = [\d.]+/([\d.]+)',raw)[1]))
        rtts.extend(dict(run=d.name,policy=policy,seq=seq,rtt_ms=v) for seq,v in samples)
    else:
        per=list(csv.DictReader((d/'per_ue.csv').open()))
        assert len(per)==int(n)
        for direction in ('ul','dl'):
            vals,delays,sec=rx(d,direction,start,end)
            assert len(vals)==len(per)
            for ue in per:
                assert abs(vals[int(ue['ue'])]-float(ue['measured_'+direction+'_mbps']))<1e-5,d
            row[direction+'_mbps']=round(sum(vals.values()),5)
            row[direction+'_active']=sum(v>0 for v in vals.values())
            if direction=='ul':
                row.update(ul_owd_p50_ms=pct(delays,.5),ul_owd_p95_ms=pct(delays,.95),
                           jain_ul=round(sum(vals.values())**2/len(vals)/sum(x*x for x in vals.values()),4))
            rates.extend(dict(run=d.name,direction=direction,second=i,mbps=round(v*8/1e6,6)) for i,v in enumerate(sec))
        devices.extend(dict(run=d.name,**ue) for ue in per)
    print(d.name,row['rtt_p50_ms'],row['ul_mbps'],row['dl_mbps'],row['ul_prb_slot_pct'],row['ul_active'],row['ul_failures_log'],row['rlf_log'])
    rows.append(row)
save('metrics.csv',rows);save('rtt.csv',rtts);save('throughput.csv',rates);save('per_ue.csv',devices)
