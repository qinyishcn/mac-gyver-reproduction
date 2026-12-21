"""All input tables are public. Error bars use independent seeds."""
from process_results import *
import pandas as pd
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
mpl.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','axes.labelcolor':'#223149','axes.titlecolor':'#152b40','figure.facecolor':'white','pdf.fonttype':42})
readcsv=lambda name:pd.read_csv('processed_data/'+name+'.csv')
z=readcsv('confidence');data=readcsv('windows');cdf=readcsv('cdf');u=readcsv('ue');debt=readcsv('debt')
colors=['#445874','#198586','#c7750b','#8556aa','#c64051']
def canvas(title,nr=1,nc=1,leg=True):
 f,ax=plt.subplots(nr,nc,figsize=(max(7.4,5.25*nc),3.55*nr+.95),squeeze=False)
 f.suptitle(title,x=.07,y=.987,ha='left',fontsize=14,weight='bold',color='#152b40')
 if leg:f.legend([plt.Line2D([0],[0],color=c,lw=2) for c in colors],['A  PF','B  AUG + PF','C  CA','D  AUG + CA','E  Predictive'],ncol=5,frameon=False,loc='upper center',bbox_to_anchor=(.5,1-.37/f.get_figheight()),fontsize=9)
 for a in ax.flat:a.grid(axis='y',color='#e0e6ed',lw=.7);a.set_axisbelow(True)
 return f,ax.flatten()
def savefig(f,path):
 p=Path('figures')/path;p.parent.mkdir(parents=True,exist_ok=True)
 f.tight_layout(rect=(0,0,1,1-.8/f.get_figheight()))
 for ext in ['.png','.pdf']:f.savefig(str(p)+ext,dpi=160,bbox_inches='tight',metadata={'Creator':'MAC-Gyver batch v3'})
 plt.close(f)
def lines(a,d,m,y,x='UE count',key='n',title=''):
 for j,alg in enumerate('ABCDE'):
  h=d[(d.alg==alg)&(d.metric==m)].sort_values(key)
  if h.empty:continue
  a.errorbar(h[key],h['mean'],yerr=(h.hi-h.lo)*.5,color=colors[j],marker='os^D*'[j],lw=1.6,ms=5,capsize=2,elinewidth=.8)
 a.set(xlabel=x,ylabel=y,title=title);a.xaxis.set_major_locator(MaxNLocator(integer=True))
def axisdata(prefix):
 d=z[z.case.str.fullmatch(prefix+r'\d+')].copy()
 d['x']=d.case.str[len(prefix):].astype(int);return d
def draw():
 f,ax=canvas('Latency distribution at 10 UEs',2,2)
 for a,c in zip(ax,['rr','periodic','edge','ai10']):
  for j,alg in enumerate('ABCDE'):
   h=cdf[(cdf.case==c)&(cdf.n==10)&(cdf.alg==alg)&(cdf.timely==0)].groupby('ms').fraction.mean()
   a.plot(h.index,h.values,color=colors[j])
  a.set(title=c,xlabel='Delay (ms)',ylabel='Fraction of generated sets',ylim=(0,1.03))
 savefig(f,'baseline/latency_cdf')
 for c,txt in [('periodic','Periodic reports'),('rr','ICMP round trips'),('edge','Edge inference'),('ai10','AI bursts')]:
  f,ax=canvas(txt+'  /  delay by UE count',2,2)
  for a,m in zip(ax,['mean_ms','p50','p95','p99']):lines(a,z[z.case==c],m,'Delay (ms)',title=m.replace('_ms','').upper())
  savefig(f,'baseline/'+c+'_latency')
 d=z[z.case=='xr80']
 f,ax=canvas('XR  /  fixed rate per UE',2,2)
 for a,m,y in zip(ax,['tsr','p5','target_pct','goodput'],['On-time sets (%)','5th percentile UE TSR (%)','UEs reaching target (%)','On-time Mbit/s']):lines(a,d,m,y)
 savefig(f,'xr/users')
 r=axisdata('rb')
 f,ax=canvas('XR  /  class reliability under a PRB cap',1,2)
 for a,m,label,target in zip(ax,['vr','cg'],['VR, 10 ms','Cloud gaming, 50 ms'],[98,95]):
  lines(a,r,m,'TSR (%)','Available PRBs','x',label);a.axhline(target,ls=':',lw=1,color='#555')
 savefig(f,'xr/classes')
 f,ax=canvas('XR  /  available resources and offered load',1,2)
 lines(ax[0],r,'tsr','TSR (%)','Available PRBs','x')
 lines(ax[1],axisdata('xr').query('n==8'),'tsr','TSR (%)','Offered load (% of measured capacity)','x')
 savefig(f,'xr/budget')
 f,ax=canvas('XR  /  individual users and deadline CDF at 60 PRBs',2,2)
 for col,cls in enumerate(['VR','CG']):
  for j,alg in enumerate('ABCDE'):
   vals=np.sort(u[(u.case=='rb60')&(u.alg==alg)&(u.cls==cls)].tsr)
   ax[col].step(vals,np.arange(1,len(vals)+1)/max(1,len(vals)),color=colors[j])
   h=cdf[(cdf.case=='rb60')&(cdf.alg==alg)&(cdf.cls==cls)&(cdf.timely==1)].groupby('ms').fraction.mean()
   ax[2+col].step(h.index,h.values,color=colors[j])
  ax[col].set(xlabel='Individual UE TSR (%)',ylabel='Empirical CDF',title=cls)
  ax[2+col].set(xlabel='Deadline-limited delay (ms)',ylabel='Fraction of generated sets',xlim=(0,12 if col==0 else 55))
 savefig(f,'xr/user_cdf')
 f,ax=canvas('XR  /  resources and successful deliveries',2,2)
 for a,m,y in zip(ax,['prb_pct','empty_pct','prb_success'],['PRB-slot use (%)','Empty among decoded new TBs (%)','PRBs per on-time set']):lines(a,d,m,y)
 for j,alg in enumerate('ABCDE'):
  h=data[(data.alg==alg)&data.case.str.startswith('rb')].groupby('case')[['prb_pct','tsr']].mean().sort_values('prb_pct')
  ax[3].plot(h.prb_pct,h.tsr,'o-',color=colors[j])
 ax[3].set(xlabel='PRB-slot use (%)',ylabel='TSR (%)')
 savefig(f,'completion_aware/resources')
 f,ax=canvas('XR  /  scheduling cost and host timing',2,2)
 for a,m,y in zip(ax,['mean_us','p99_us','late_pct','cpu_pct'],['Mean allocator time (us)','P99 allocator time (us)','Slot freezes per 100 slots','gNB CPU (% of one core)']):lines(a,d,m,y)
 savefig(f,'completion_aware/timing')
 f,ax=canvas('XR  /  observed application debt, seed 0',1,2)
 for i in (0,1):
  for j,alg in enumerate('ABCDE'):
   h=debt[(debt.case=='xr80')&(debt.n==8)&(debt.rep==0)&(debt.ue==i)&(debt.alg==alg)]
   ax[i].step(h.ms,h.z,color=colors[j],lw=1.2)
  ax[i].set(xlabel='Time since first set (ms)',ylabel='Debt (sets)',title=['UE 0  /  VR','UE 1  /  CG'][i])
 savefig(f,'xr/debt')
 f,ax=canvas('AI bursts  /  5 UEs, one factor at a time',1,2)
 lines(ax[0],axisdata('ai').query('n==5'),'tsr','TSR (%)','Output (decimal kB)','x')
 t=axisdata('db')
 t=pd.concat([t,z[(z.case=='ai10')&(z.n==5)].assign(x=20)])
 lines(ax[1],t,'tsr','TSR (%)','Delay budget (ms)','x')
 savefig(f,'ai_inference/size_budget')
 f,ax=canvas('E  /  timing errors and readiness calibration',1,2,False)
 lines(ax[0],axisdata('err'),'tsr','TSR (%)','Injected absolute timing error (ms)','x')
 h=readcsv('calibration');h=h[(h.alg=='E')&(h.case=='xr80')]
 ax[1].plot([0,1],[0,1],ls=':',color='gray')
 if len(h):
  q=h.groupby('bin').apply(lambda x:pd.Series({'pred':np.average(x.p,weights=x['count']),'obs':np.average(x.actual,weights=x['count'])}))
  ax[1].plot(q.pred,q.obs,'o-',color=colors[-1])
 ax[1].set(xlabel='Predicted readiness',ylabel='Observed proxy (XR)',xlim=(0,1),ylim=(0,1.04))
 savefig(f,'predictive_completion/error')
 for k,names,labels,heading in [
 ('standardization/assistance',['u0','u1','u2','u3','u4','u5'],['U0 / gNB','U1','U2','U3','U4','Oracle'],'E  /  information available to the scheduler'),
 ('ablation/risk',['lambda0','lambda10000','u0','lambda1000000','history'],['0','10k','100k','1M','100k + history'],'E  /  empty-grant penalty and service forecast')]:
  f,ax=canvas(heading,1,2,False)
  for a,m,y in zip(ax,['tsr','empty_pct'],['On-time sets (%)','Empty among decoded new TBs (%)']):
   h=z[(z.metric==m)&(z.alg=='E')].set_index('case')
   if all(v in h.index for v in names):
    h=h.loc[names];a.errorbar(labels,h['mean'],(h.hi-h.lo)*.5,fmt='o',color=colors[-1],capsize=4)
   a.set_ylabel(y);a.tick_params(axis='x',labelrotation=12)
  savefig(f,k)
 f,ax=canvas('XR  /  reception progress of the first measured set, seed 0',1,3)
 h=readcsv('progress')
 for i,a in enumerate(ax):
  for j,alg in enumerate('ABCDE'):
   q=h[(h.alg==alg)&(h.ue==i)]
   a.step([0,*q.ms,60],[0,*q.fraction,q.fraction.iloc[-1] if len(q) else 0],where='post',color=colors[j],lw=1.7)
  a.axvline(50 if i==1 else 10,ls=':',color='grey')
  a.set(xlabel='Time after generation (ms)',ylabel='Fraction of bytes received',title=f'UE {i}  /  '+('CG' if i==1 else 'VR'),xlim=(0,55),ylim=(0,1.05))
 savefig(f,'xr/progress')
 f,ax=canvas('Periodic traffic  /  AUGUSTE window at 8 UEs',1,2)
 for a,m,y in zip(ax,['tsr','empty_pct'],['On-time sets (%)','Empty among decoded new TBs (%)']):
  for j,alg in enumerate('ABCDE'):
   h=z[(z.metric==m)&(z.alg==alg)&z.case.str.startswith('tw')].sort_values('case')
   if len(h):a.errorbar(h.case.str[2:].map(lambda x:'('+x[0]+', '+x[1]+')'),h['mean'],(h.hi-h.lo)*.5,color=colors[j],marker='o',capsize=3)
  a.set(xlabel='(TW, N)',ylabel=y)
 savefig(f,'ablation/window')
if __name__=='__main__':draw()
