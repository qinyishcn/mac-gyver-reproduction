"""Render measured distributions and across-seed Student intervals from exported CSVs."""
from pathlib import Path
import csv,math,statistics as st,os
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
root=Path(__file__).resolve().parents[1]
src=root/'processed_data';out=root/'figures'
def read(key):
 with (src/(key+'.csv')).open() as f:return list(csv.DictReader(f))
def pick(rs,**k):return [r for r in rs if all(r[x]==str(v) for x,v in k.items())]
def vals(rs,col):return np.array([float(r[col]) for r in rs])
def ci(x):
 if not len(x):return np.nan,0
 return np.mean(x),(np.std(x,ddof=1)*[0,0,12.7062,4.30265,3.18245,2.77645][len(x)]/math.sqrt(len(x)) if len(x)>1 else 0)
colors={'PF':'#344E68','01':'#C56924','11':'#8060A8','12':'#007E78','21':'#1E77BE','Fixed':'#007E78','Refined':'#C56924'}
def label(k):return ('AUGUSTE ('+k[0]+','+k[1]+')') if k.isdigit() else k
mpl.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','axes.titleweight':'bold','axes.titlecolor':'#192F43','axes.labelcolor':'#26394C','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#b5c4ce','axes.grid':True,'grid.color':'#dce4ea','grid.linewidth':.6,'axes.axisbelow':True,'pdf.fonttype':42,'legend.frameon':False})
def canvas(title,policies,cols=2,rows=2,sz=None):
 f,ax=plt.subplots(rows,cols,figsize=sz or (12,3.45*rows+1.25),squeeze=False)
 f.suptitle(title,x=.068,y=.98,ha='left',size=15,weight='bold',color='#132D43')
 if policies:
  f.legend(handles=[Line2D([0],[0],color=colors[p],label=label(p),lw=2.5) for p in policies],ncol=len(policies),loc='upper left',bbox_to_anchor=(.06,.945),fontsize=9)
 return f,ax.ravel()
def finish(f,name,subtitle=''):
 path=out/('proactive_ul' if name.startswith(('rr','edge','periodic')) else 'frequency_selective_ul')
 path.mkdir(parents=True,exist_ok=True)
 h=f.get_figheight()
 f.tight_layout(rect=(.025,.46/h,.992,1-.9/h),pad=1.1,w_pad=2.2,h_pad=2.1)
 f.text(.067,.02,subtitle or 'mac-emu   /   Bars and bands show 95% t intervals across seeds when replicated. CDFs pool observations.',fontsize=8,color='#405873')
 for ext in ('png','pdf'):f.savefig(path/(name+'.'+ext),dpi=180,bbox_inches='tight',pad_inches=.15)
 plt.close(f)
def series(ax,rs,policies,xk,xs,yk,title,xlabel,ylabel,labels=None):
 for i,p in enumerate(policies):
  sub=pick(rs,policy=p)
  m,e=np.array([ci(vals(pick(sub,**{xk:x}),yk)) for x in xs]).T
  x=np.arange(len(xs)) if labels else np.array(xs)
  ax.errorbar(x+(i-(len(policies)-1)/2)*.055,m,yerr=e,fmt='o-',lw=1.7,markersize=4,capsize=2,color=colors[p],label=label(p))
 ax.set_xticks(x,labels or xs);ax.set(xlabel=xlabel,ylabel=ylabel,title=title)
def cdf(ax,rs,policies,k,title,xlabel):
 for p in policies:
  v=np.sort(vals(pick(rs,policy=p),k))
  if len(v):ax.step(v,100*np.arange(1,len(v)+1)/len(v),where='post',color=colors[p],lw=1.6)
 ax.set(title=title,xlabel=xlabel,ylabel='Empirical CDF (%)',ylim=(0,101))
def pro():
 rows=read('proactive');pk=read('packets');sizes=read('sizes')
 ns=sorted(set(int(r['ues']) for r in rows))
 for mode,title,pol in [('rr','Request-response  /  ICMP, 300 B',['PF','01','12']),('periodic','Autonomous reporting  /  MGEN, 97 packets/s',['PF','01','11','12']),('edge','Edge inference  /  Arctic Embed XS',['PF','01','12','21'])]:
  rs=pick(rows,mode=mode);pp=pick(pk,mode=mode)
  f,ax=canvas(title,pol,3,2,(14.4,8))
  for a,m,t,y in zip(ax,
   {'rr':['p50_ms','p95_ms','p99_ms','grant_s','empty','slot_pct'],'periodic':['mean_ms','p95_ms','jitter_ms','pdr','prb_pct','mean_ms_gain_pct'],'edge':['mean_ms','network_ms','compute_ms','queue_ms','p95_ms','prb_pct']}[mode],
   {'rr':['Median RTT','P95 RTT','P99 RTT','Flagged new grants','Empty proactive grants','Scheduled slots per UE'],'periodic':['Mean one-way delay','P95 one-way delay','Mean absolute delay change','Delivery ratio','UL resource use','Mean delay reduction vs PF'],'edge':['Mean end-to-end RTT','Transport residual','Tokenization and inference','Server queue','P95 end-to-end RTT','UL resource use']}[mode],
   {'rr':['ms','ms','ms','grants/s','grants per run','% of UL opportunities'],'periodic':['ms','ms','ms','%','% PRB-slots','%'],'edge':['ms','ms','ms','ms','ms','% PRB-slots']}[mode]):
   series(a,rs,pol,'ues',ns,m,t,'Number of UEs',y)
  finish(f,mode+'_scaling')
  f,ax=canvas(title+'  /  latency distributions',pol,3,2,(14.4,8))
  for a,n in zip(ax,ns):cdf(a,pick(pp,ues=n),pol,'latency_ms',str(n)+' UE'+('s' if n>1 else ''),'One-way delay (ms)' if mode=='periodic' else 'RTT (ms)')
  for a in ax[len(ns):]:a.axis('off')
  finish(f,mode+'_cdf')
  if mode=='periodic':
   f,ax=canvas('Periodic reporting  /  resource cost and latency',pol,2,1,(12,5.25))
   for p in pol:
    for n in ns:
     q=pick(rs,ues=n,policy=p);x,xe=ci(vals(q,'prb_pct'));y,ye=ci(vals(q,'mean_ms'))
     ax[0].errorbar(x,y,xerr=xe,yerr=ye,fmt='o',ms=5,capsize=2,color=colors[p]);ax[0].annotate(str(n),(x,y),xytext=(3,3),textcoords='offset points',size=7)
   ax[0].set(xlabel='UL PRB-slot use (%)',ylabel='Mean one-way delay (ms)',title='Point labels show UE count')
   series(ax[1],rs,pol,'ues',ns,'goodput_mbps','Delivered payload rate','Number of UEs','Mbit/s')
   finish(f,'periodic_cost')
  if mode!='edge':continue
  f,ax=canvas(title+'  /  response by prompt length',pol,3,2,(14.4,8))
  for a,n in zip(ax,ns):
   for p in pol:
    sub=pick(sizes,ues=n,policy=p);x=np.arange(50,101)
    y,e=np.array([ci(vals(pick(sub,words=k),'avg_ms')) for k in x]).T
    a.plot(x,y,color=colors[p],lw=1.4);a.fill_between(x,y-e,y+e,color=colors[p],alpha=.09)
   a.set(title=f'{n} UE'+('s' if n>1 else ''),xlabel='Input words',ylabel='Mean RTT (ms)')
  for a in ax[len(ns):]:a.axis('off')
  finish(f,'edge_sizes')
  f,ax=canvas('Mean inference RTT  /  UE count by input size',[],2,2,(13,8))
  grid=[]
  for p in pol:
   sub=pick(sizes,policy=p);grid.append(np.array([[np.mean(vals(pick(sub,words=k,ues=n),'avg_ms')) for k in range(50,101)] for n in ns]))
  for a,p,z in zip(ax,pol,grid):
   a.grid(False);im=a.imshow(z,cmap='viridis',aspect='auto',vmin=np.nanmin(grid),vmax=np.nanmax(grid),origin='lower',interpolation='nearest')
   a.set_yticks(range(len(ns)),ns);a.set_xticks(range(0,51,10),range(50,101,10));a.set(title=label(p),xlabel='Input words',ylabel='UE count');f.colorbar(im,ax=a,label='Mean RTT (ms)',shrink=.86)
  finish(f,'edge_heatmap','mac-emu   /   51 input lengths. All panels share the same color scale. Per-size intervals are in sizes_ci.csv.')
def freq():
 rs=read('frequency');ue=read('ue');rb=read('prb');pol=['PF','Fixed','Refined']
 hom=['v0','v1','v2','v5'];mix=['v0','mix8','mix16','mix24','v5']
 for seq,name,title,labs,xlab in [(hom,'mobility','Homogeneous mobility  /  32 UEs',['0.5 Hz','1 km/h','2 km/h*','5 km/h'],'UE mobility  (* extension)'),(mix,'mixed','Mixed mobility  /  32 UEs',['0','8','16','24','32'],'UEs moving at 5 km/h')]:
  f,ax=canvas(title,pol,3,2,(14.4,8))
  for a,k,t,y in zip(ax,['ul_mbps','gain_pct','jain','srs_corr','prb_pct','late_pct'],['Aggregate UL throughput','Gain relative to PF','Jain fairness','Adjacent SRS profiles','UL resource use','Host timing overruns'],['Mbit/s','%','Index','Pearson correlation','% PRB-slots','Late slots (%)']):
   series(a,rs,pol,'profile',seq,k,t,xlab,y,labs)
  finish(f,name)
  f,ax=canvas(title+'  /  per-UE throughput',pol,3,2,(14.4,8))
  for a,pr,txt in zip(ax,seq,labs):cdf(a,pick(ue,profile=pr),pol,'ul_mbps',txt if name=='mobility' else txt+' moving UEs','UL throughput (Mbit/s)')
  for a in ax[len(seq):]:a.axis('off')
  finish(f,name+'_cdf')
 f,ax=canvas('Frequency allocation  /  32 UEs, 96 dB',pol)
 for a,pr,txt in zip(ax,hom,['Quasi-static','1 km/h','2 km/h (extension)','5 km/h']):
  for p in pol:
   values=vals(pick(rb,profile=pr,policy=p),'share_pct').reshape(-1,106)
   y,e=np.array([ci(t) for t in values.T]).T;x=np.arange(106)
   a.plot(x,y,color=colors[p],lw=1.2);a.fill_between(x,y-e,y+e,color=colors[p],alpha=.1)
  a.set(title=txt,ylabel='Share of new PRB allocations (%)',xlabel='PRB index')
 finish(f,'prb')
 f,ax=canvas('Throughput distribution  /  32 UEs, mixed groups',pol)
 for a,hz,txt in zip(ax[:2],['0.5','16.2'],['16 quasi-static UEs','16 mobile UEs at 5 km/h']):cdf(a,pick(ue,profile='mix16',hz=hz),pol,'ul_mbps',txt,'UL throughput (Mbit/s)')
 for a,pr in zip(ax[2:],['paper96','paper110']):
  series(a,summarize_groups(ue,pr),pol,'hz',['0.5','6.48','16.2'],'rate',pr[5:]+' dB  /  16 + 8 + 8','Speed class','Mean UL per UE (Mbit/s)',['Quasi-static','2 km/h','5 km/h'])
 finish(f,'groups')
 f,ax=canvas('Intermittent mobility  /  32-UE state and path length',[],2,2,(13,8))
 tracks=pick(read('tracks'),rep=0)
 for i in range(32):
  tr=pick(tracks,ue=i);x=[float(t['start_s']) for t in tr]+[float(tr[-1]['end_s'])];y=[float(t['start_m']) for t in tr]+[float(tr[-1]['end_m'])]
  ax[0].plot(x,y,color=plt.cm.viridis(i/33),lw=1.1)
  for r in tr:ax[1].broken_barh([(float(r['start_s']),float(r['end_s'])-float(r['start_s']))],(i-.42,.84),facecolors=colors['Fixed'] if int(r['speed_kmh']) else '#dce5ed')
  if i==1:
   ax[2].plot(x,y,color=colors['PF'],lw=2)
   ax[3].step(x,[int(t['speed_kmh']) for t in tr]+[int(tr[-1]['speed_kmh'])],where='post',color=colors['Fixed'],lw=2)
 for a,t,y in zip(ax,['Cumulative path length, all UEs','Teal = moving, grey = paused','UE 1  /  path length','UE 1  /  speed'],['Distance (m)','UE index','Distance (m)','Speed (km/h)']):a.set(title=t,xlabel='gNB channel clock (s)',ylabel=y)
 finish(f,'levy_tracks','First seed. Derived from the simulator epoch table, checked against the gNB log. The mobility model has no geographic coordinates.')
 f,ax=canvas('Intermittent mobility  /  throughput and grant MCS',pol)
 for i,p in enumerate(pol):
  m,e=ci(vals(pick(rs,profile='levy',policy=p),'ul_mbps'));ax[0].bar(i,m,yerr=e,capsize=4,color=colors[p],width=.6)
 ax[0].set_xticks(range(3),pol);ax[0].set(title='Aggregate UL throughput',ylabel='Mbit/s')
 cdf(ax[1],pick(ue,profile='levy'),pol,'ul_mbps','Per-UE distribution','UL throughput (Mbit/s)')
 mc=read('mcs')
 for a,m in zip(ax[2:],[0,1]):
  for p in pol:
   sub=pick(mc,policy=p,moving=m);h=np.bincount(vals(sub,'mcs').astype(int),weights=vals(sub,'grants'),minlength=29)
   a.step(np.arange(len(h)),100*np.cumsum(h)/h.sum(),where='post',color=colors[p])
  a.set(title='Moving' if m else 'Paused',xlabel='MCS index, first transmission',ylabel='Grant CDF (%)',xlim=(10,29))
 finish(f,'levy_mcs')
 f,ax=canvas('SRS persistence and scheduling gain  /  32 UEs',pol,2,1,(12,5.4))
 for a,q in zip(ax,[hom+['mix8','mix16','mix24','levy'],['levy']]):
  for p in pol[1:]:
   for j,pr in enumerate(q):
    sub=pick(rs,profile=pr,policy=p)
    if len(q)==1:
     a.scatter(vals(sub,'srs_corr'),vals(sub,'gain_pct'),color=colors[p],s=34)
    else:
     x,xe=ci(vals(sub,'srs_corr'));y,ye=ci(vals(sub,'gain_pct'))
     a.errorbar(x,y,xerr=xe,yerr=ye,color=colors[p],marker='o',capsize=2)
     if p=='Fixed':a.annotate(pr,(x,y),xytext=(1,6+7*(j%2)),textcoords='offset points',size=7)
  a.axhline(0,color='#a6b3bc',lw=.8);a.set(xlabel='Adjacent SRS power-profile correlation',ylabel='UL gain over PF (%)',title='96 dB, group means' if len(q)>1 else 'Lévy-walk, individual seeds')
 finish(f,'srs_gain')
 states=read('srs_state')
 subset=[]
 for r in states:
  if r['profile'] in hom+['levy']:
   r['state']=r['profile']+(r['moving'] if r['profile']=='levy' else '')
   subset.append(r)
 f,ax=canvas('Do the selected PRBs remain strong?  /  32 UEs, 96 dB',pol,2,2,(13,8))
 for a,k,t,y in zip(ax,['before_ratio','next_ratio','srs_corr','age_ms'],['Last SRS before grant','First SRS after grant','Adjacent SRS profiles','Age of last SRS at decision'],['Selected / wideband power','Selected / wideband power','Pearson correlation','Mean age (ms)']):
  series(a,subset,pol,'state',hom+['levy0','levy1'],k,t,'Mobility or intermittent state',y,['Static','1 km/h','2 km/h','5 km/h','Pause','Move'])
  if 'ratio' in k:a.axhline(1,ls=':',lw=1,color='#607D8B')
 finish(f,'srs_retention','Average by seed, 95% t intervals. Each SRS is normalized separately. Pause and Move are from the intermittent profile. These are not instantaneous PUSCH measurements.')
def summarize_groups(ue,pr):
 sub=pick(ue,profile=pr);out=[]
 for p in ['PF','Fixed','Refined']:
  for hz in ['0.5','6.48','16.2']:
   for r in set(x['rep'] for x in sub):
    out.append(dict(policy=p,hz=hz,rate=np.mean(vals(pick(sub,policy=p,hz=hz,rep=r),'ul_mbps'))))
 return out
if __name__=='__main__':pro();freq()
