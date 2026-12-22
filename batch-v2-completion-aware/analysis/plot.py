from aggregate import *
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.right':False,'axes.spines.top':False,'pdf.fonttype':42,'axes.grid':True,'axes.axisbelow':True,'grid.alpha':.23,'axes.titleweight':'semibold','axes.titlelocation':'left','axes.titlepad':8,'axes.labelpad':5})
names=['Reactive + PF','AUGUSTE + PF','Reactive + Completion-aware','AUGUSTE + Completion-aware']
titles={'rr':'ICMP request–response','edge':'Edge inference','periodic':'Periodic reporting'}
style=[dict(color=c,marker=m,ls=l,lw=1.65,ms=5,mfc='white',mew=1.2) for c,m,l in zip(['#2B5C99','#DD7520','#187F70','#8B419B'],'os^D',['-','--','-.',':'])]
legend=[Line2D([],[],label=x,**s) for x,s in zip(names,style)]
maps={3:('ul_mean','Mean UL latency (ms)'),4:('ul_p50','Median UL latency (ms)'),5:('ul_p95','P95 UL latency (ms)'),6:('ul_p99','P99 UL latency (ms)'),10:('completion','Completion ratio (%)'),11:('on_time','On-time completion (%)'),12:('miss','Deadline misses (%)'),13:('ue_p5','P5 of UE on-time ratios (%)'),14:('util','PUSCH utilization (%)'),15:('empty','Empty grants (%)'),16:('pro_empty','Empty proactive grants (%)'),17:('empty_share','Empty grant resource share (%)'),18:('efficiency','Delivered bits / PRB-symbol'),19:('cost','PRB-symbols / on-time set'),20:('ul_mean','Mean UL latency (ms)'),21:('ul_p99','P99 UL latency (ms)'),22:('on_time','On-time completion (%)'),23:('candidates','Mean candidate count'),24:('competition','Resource contention (%)'),25:('one','Single-PUSCH completion (%)'),26:('attempts','PUSCH attempts / completed set')}
cdf={1:('end','End-to-end latency (ms)'),2:('ul','UL completion latency (ms)'),8:('fraction','Fraction delivered by deadline (%)'),9:('ue','UE on-time ratio (%)')}
lookup={(x['mode'],int(x['n']),x['policy'],x['metric']):[float(x[j]) for j in ('mean','lower','upper')] for x in rows('metrics_ci')}
def sample(mode):
 v=co.defaultdict(list)
 for t,cols in [('per_ue',[('ue','on_time')]),('pdu_set_log',[('ul','ul_ms'),('fraction','fraction')]),('transactions',[('end','e2e_ms')])]:
  for d in csv.DictReader((dest/(t+'.csv')).open()):
   if d['mode']!=mode:continue
   for k,col in cols:
    val=float(d[col])
    if math.isfinite(val):v[k,int(d['n']),d['policy'],int(d['rep'])].append(val)
 return {k:np.sort(u) for k,u in v.items()}
def cdfplot(ix,v):
 key,label=cdf[ix]
 fig,axes=plt.subplots(2,3,figsize=(11.6,6.9),sharey=True)
 fig.subplots_adjust(left=.07,right=.979,top=.866,bottom=.21,hspace=.42,wspace=.16)
 for ax,n in zip(axes.flat,Ns):
  allx=np.concatenate([v[key,n,a,r] for a in arms for r in cfg['rep']])
  perc=ix in [8,9]
  grid=np.unique(np.r_[0,np.percentile(allx,np.linspace(0,100,651)) if len(np.unique(allx))>651 else allx,100 if perc else max(allx)])
  for j,a in enumerate(arms):
   series=[v[key,n,a,r] for r in cfg['rep']]
   yy=np.array([np.searchsorted(u,grid,side='right')*100/len(u) for u in series])
   y=yy.mean(axis=0);h=2.77645*yy.std(axis=0,ddof=1)/math.sqrt(5)
   ax.fill_between(grid,(y-h).clip(0,100),(y+h).clip(0,100),color=style[j]['color'],alpha=.09,step='post')
   ax.step(grid,y,where='post',markevery=(j,max(4,len(grid)//5)),**style[j])
   for b,c,e in zip(grid,y,h):table.append(dict(n=n,policy=a,x=b,cdf=c,lower=c-e,upper=c+e))
  ax.set_ylim(-2,103);ax.set_title(f'{n} UE',fontsize=10);ax.set_yticks([0,25,50,75,100])
  if perc:ax.set_xlim(-1,101);ax.set_xticks([0,25,50,75,100])
  else:
   ax.set_xlim(left=0)
   ax.axvline(cfg['ul_ms'] if ix==2 else cfg['end_ms'][mode],lw=1,color='#606970',ls=':')
 fig.text(.5,.118,label,ha='center',size=11)
 fig.text(.016,.55,'Cumulative probability (%)',rotation=90,va='center',size=11)
 return fig,key+'_cdf',label
def mainplot(ix):
 scatter=20<=ix<=22
 fig,ax=plt.subplots(figsize=(8.1,5.55))
 fig.subplots_adjust(left=.145,right=.96,bottom=.29,top=.855)
 key,label=maps[ix]
 for j,a in enumerate(arms):
  ar=[]
  for n in Ns:
   x,xl,xh=lookup[mode,n,a,'util'] if scatter else [n,n,n]
   y,yl,yh=lookup[mode,n,a,key]
   ar.append([x,xl,xh,y,yl,yh])
   table.append(dict(n=n,policy=a,x=x,xlow=xl,xhigh=xh,y=y,ylow=yl,yhigh=yh))
  x,xl,xh,y,yl,yh=np.array(ar).T
  if not np.isfinite(y).any():continue
  ax.errorbar(x,y,yerr=np.abs([y-yl,yh-y]),xerr=np.abs([x-xl,xh-x]) if scatter else None,capsize=2.5,elinewidth=.85,**style[j])
  if scatter:
   for i in [0,5]:ax.annotate(str(Ns[i]),(x[i],y[i]),xytext=(4,4+j*2),textcoords='offset points',size=8,color=style[j]['color'])
 if not scatter:ax.set_xticks(Ns)
 ax.set_xlabel('PUSCH utilization (%)    ·    path in UE order 1, 3, 5, 7, 9, 10' if scatter else 'Number of UEs')
 ax.set_ylabel(label)
 if ix==16:ax.text(.015,.96,'Reactive policies: N/A',va='top',transform=ax.transAxes,fontsize=9)
 if ix==19:ax.set_yscale('log')
 if ix in [10,11,12,13,14,15,16,17,22,24,25]:
  y0,y1=ax.get_ylim();ax.set_ylim(max(-2,y0),min(102,y1))
 return fig,key+('_tradeoff' if scatter else ''),label
def split():
 fig,axes=plt.subplots(2,2,figsize=(10,7))
 fig.subplots_adjust(top=.86,bottom=.19,left=.091,right=.98,hspace=.42,wspace=.22)
 for ax,key,label in zip(axes.flat,['wait_ms','grant_air_ms','tail_ms','retry_ms'],['Ready to grant','Residual grant to UE transmission','Reception and follow-up service','Observed retry scheduling to transmission']):
  for j,a in enumerate(arms):
   y,yl,yh=np.array([lookup[mode,n,a,key] for n in Ns]).T
   ax.errorbar(Ns,y,yerr=np.abs([y-yl,yh-y]),capsize=2,elinewidth=.8,**style[j])
   for n,b,c,e in zip(Ns,y,yl,yh):table.append(dict(n=n,policy=a,stage=key,mean=b,lower=c,upper=e))
  ax.set_xticks(Ns);ax.set_title(label,fontsize=10);ax.set_ylabel('Mean (ms)')
 fig.text(.5,.11,'Number of UEs',ha='center')
 return fig,'stages','UL latency components'
for mode in modes:
 v=sample(mode)
 out=root/'figures'/mode;out.mkdir(exist_ok=True,parents=True)
 for ix in range(1,27):
  table=[]
  fig,key,label=cdfplot(ix,v) if ix in cdf else split() if ix==7 else mainplot(ix)
  fig.suptitle(titles[mode]+'    /    '+label+('  ·  CDF' if ix in cdf else ''),x=.055,y=.968,ha='left',size=13,color='#1b3750',weight='bold')
  fig.legend(handles=legend,loc='lower center',bbox_to_anchor=(.5,.012),ncol=2,frameon=False,fontsize=9)
  file=out/f'{ix:02}_{key}'
  for ext in ('png','pdf'):fig.savefig(file.with_suffix('.'+ext),dpi=300)
  export(file.with_suffix('.csv'),table);plt.close(fig)
 print(mode,flush=True)
