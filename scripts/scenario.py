import sys,os
from pathlib import Path
name=sys.argv[1]
profile,policy,count,loss=name.split('-')
count=int(count)
assert 1<=count<=32 and profile in ('static','mixed','slow','fast') and policy in ('pf','auguste','fixed','refined')
out=Path('mg-lab/scenarios')/name
out.mkdir(exist_ok=True)
src=Path('examples_macemu/scenarios')
g=(src/'static-2ue/gnb.yaml').read_text()
if policy=='auguste':
    g=g.replace('    ul_rb_alloc_policy:', '''    ul_candidate_request_policy: "auguste"
    dl_tx_observers: ["auguste"]
    ul_grant_result_observers: ["auguste"]
    ul_rb_alloc_policy:''')
if policy in ['fixed','refined']:
    g=g.replace('ul_rb_alloc_policy: "proportional_fair"', 'ul_rb_alloc_policy: "freqsel_'+('dp' if policy=='fixed' else 'refined')+'"')
c=(src/'static-2ue/channel.yaml').read_text()
c=c[c.index('gnb:'):c.index('fading_profiles:')]
c=c.replace('fixed_db: 80','fixed_db: '+str(int(loss)))
c+='fading_profiles:\n'
groups={}
for i in range(count):
    hz={'static':0,'slow':0.5,'fast':16.2,'mixed':[0.5,6.48,0.5,16.2][i%4]}[profile]
    groups.setdefault(hz,[]).append(i)
for j,hz in enumerate(groups):
    c+=f"""  chan{j}:
    type: cdl
    cdl_profile: {'C' if profile=='static' else 'B'}
    delay_spread_ns: {30 if profile=='static' else 300}
    doppler_hz: {hz}
"""
c+="""radio_profiles:
  em9293:
    bler_floor: 1.2e-5
    pucch_dtx_window_ns: 475
    pucch_dtx_sigma_ns: 140

ues:
"""
for j,ids in enumerate(groups.values()):
    c+=f"""  - ue_ids: {ids}
    radio_profile: em9293
    pathloss_model: near_cell
    fading_profile: chan{j}
"""
meta=dict(ues=count,duration_s=int(os.getenv('DURATION',20)),warmup_s=int(os.getenv('WARMUP',8)),dl_mbps=int(os.getenv('DL',10)),ul_mbps=int(os.getenv('UL',60)),mode='throughput')
(out/'channel.yaml').write_text(''.join(f'#@ {k}: {v}\n' for k,v in meta.items())+'\n'+c)
(out/'gnb.yaml').write_text(g)
