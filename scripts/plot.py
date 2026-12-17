"""Build figures from recomputed CSVs. No paper values or interpolated runs."""
from pathlib import Path
import csv,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter
data=Path(sys.argv[1] if len(sys.argv)>1 else 'data')
figs=Path(sys.argv[2] if len(sys.argv)>2 else 'figures')
figs.mkdir(parents=True,exist_ok=True)
def read(name):
    with (data/name).open() as f:return list(csv.DictReader(f))
rows=read('metrics.csv')
c={'pf':'#52647e','auguste':'#007d70','fixed':'#1479bc','refined':'#ca591e'}
labels={'pf':'PF','auguste':'AUGUSTE','fixed':'Fixed','refined':'Refined'}
plt.rcParams.update({'font.size':10,'text.color':'#17293b','axes.labelcolor':'#33475c','axes.edgecolor':'#ced9e3','axes.spines.right':False,'axes.spines.top':False,'axes.titleweight':'bold','axes.titlelocation':'left','xtick.color':'#45566a','ytick.color':'#45566a','figure.dpi':120})
def grid(ax):
    ax.set_axisbelow(True)
    ax.grid(axis='y',color='#dce4ec',lw=.7)
    ax.tick_params(length=0,pad=6)
def finish(fig,name):
    fig.savefig(figs/(name+'.png'),dpi=175,bbox_inches='tight',pad_inches=.2)
    plt.close(fig)
def bars(ax,rs,metric,title,fmt='.2f'):
    grid(ax)
    y=[float(r[metric]) for r in rs]
    rect=ax.bar([labels[r['policy']] for r in rs],y,color=[c[r['policy']] for r in rs],width=.62)
    ax.bar_label(rect,labels=[format(v,fmt) for v in y],padding=4,fontsize=10)
    ax.set_ylim(0,max(y)*1.22)
    ax.set_title(title,pad=12,fontsize=11)
pings=sorted([r for r in rows if r['kind']=='icmp'],key=lambda r:(r['policy']!='pf',r['tw'],r['last_n']))
for r in pings:
    if r['policy']=='auguste':
        key='a'+r['tw']+r['last_n']
        labels[key]=f"({r['tw']}, {r['last_n']})"
        c[key]='#007d70' if r['tw']=='1' else '#b45019'
        r['policy']=key
if pings:
    fig,(a,b,h)=plt.subplots(1,3,figsize=(11.8,3.5),gridspec_kw={'width_ratios':[1.68,1,1]},layout='constrained')
    rtt=read('rtt.csv')
    for r in pings:
        x=sorted(float(v['rtt_ms']) for v in rtt if v['run']==r['run'])
        a.step([0]+x+[max(float(z['rtt_ms']) for z in rtt)],np.r_[0,np.arange(1,len(x)+1)/len(x),1],where='post',lw=2.3,color=c[r['policy']],label=f"{labels[r['policy']]}   {r['rtt_p50_ms']} ms")
    a.set_title('ICMP round-trip time',fontsize=11,pad=12)
    a.set_xlabel('RTT (ms)    /    AUGUSTE settings shown as (TW, N)')
    a.set_xlim(left=0)
    a.yaxis.set_major_formatter(PercentFormatter(1))
    a.legend(title='Median  ·  (TW, N)',loc='lower right',fontsize=9,frameon=False)
    grid(a)
    bars(b,pings,'new_grants_per_s','New UL grants / s','.1f')
    bars(h,pings,'ul_prb_slot_pct','UL PRB-slot use (%)','.3f')
    finish(fig,'proactive')
u=[r for r in rows if int(r['ues'])>1 and r['kind']=='udp']
if u:
    series=read('throughput.csv')
    ordered=['pf','fixed','refined']
    groups=sorted(set((int(r['ues']),int(r['loss_db'])) for r in u))
    fig,axes=plt.subplots(len(groups),3,figsize=(12,3.55*len(groups)),squeeze=False,layout='constrained',gridspec_kw={'width_ratios':[1,1,1.5]})
    for (n,loss),(a,b,h) in zip(groups,axes):
        sub=sorted([r for r in u if int(r['loss_db'])==loss and int(r['ues'])==n],key=lambda r:ordered.index(r['policy']))
        bars(a,sub,'ul_mbps',f'{loss} dB   |   UL receive rate (Mbit/s)')
        bars(b,sub,'ul_prb_slot_pct','UL PRB-slot use (%)','.1f')
        for r in sub:
            x=[float(v['mbps']) for v in series if v['run']==r['run'] and v['direction']=='ul']
            h.plot(np.arange(len(x))+1,x,linewidth=1.6,color=c[r['policy']],label=labels[r['policy']])
        grid(h)
        h.set_title(f'{n} UEs   |   UL receive rate (Mbit/s)',fontsize=11,pad=12)
        h.set_xlabel('Measurement second')
        h.set_ylim(bottom=0)
        h.legend(ncol=3,frameon=False,fontsize=9,loc='lower center')
    finish(fig,'frequency')
