from process_results import rows,save
from pathlib import Path
from statistics import mean,stdev,median
import os,math,collections,csv
os.chdir(Path(__file__).resolve().parents[1])
R=Path('reports');R.mkdir(exist_ok=True)
D=Path('processed_data')
def get(name):return rows(D/(name+'.csv'))
pro=get('proactive');freq=get('frequency');ue=get('ue');sz=get('sizes');mc=get('mcs')
def q(data,**k):return [r for r in data if all(r[a]==str(v) for a,v in k.items())]
def M(t,col,**k):return mean(float(x[col]) for x in q(t,**k))
def F(profile,pol='PF',key='ul_mbps'):return M(freq,key,profile=profile,policy=pol)
def P(mode,n,policy,k):return M(pro,k,mode=mode,ues=n,policy=policy)
def s(t,k,fmt='.2f'):return format(M(t,k),fmt)
def pa(mode):return {'rr':['PF','01','12'],'edge':['PF','01','12','21'],'periodic':['PF','01','11','12']}[mode]
def show(p):return p if not p.isdigit() else '('+p[0]+','+p[1]+')'
def table(head,data):
 return '\n| '+' | '.join(head)+' |\n|'+'|'.join('---' for _ in head)+'|\n'+''.join('| '+' | '.join(str(x) for x in line)+' |\n' for line in data)+'\n'
def fig(title,name):
 base='../figures/'+('proactive_ul/' if name.startswith(('rr','periodic','edge')) else 'frequency_selective_ul/')+name
 return f'\n![{title}]({base}.png)\n\n[下载 {title} PDF]({base}.pdf)\n\n'
def ci(data,col):
 vals=[float(x[col]) for x in data]
 if len(vals)==1:return '单次'
 m=mean(vals);h=stdev(vals)*[0,0,12.7062,4.30265,3.18245,2.77645][len(vals)]/len(vals)**.5
 return f'[{m-h:+.1f}, {m+h:+.1f}]'
N=sorted(set(int(x['ues']) for x in pro));pols=['PF','Fixed','Refined']
profiles={'v0':'全准静态','v1':'全 1 km/h','v2':'全 2 km/h（扩展）','v5':'全 5 km/h','mix8':'8 人移动','mix16':'16 人移动','mix24':'24 人移动','paper96':'16/8/8，96 dB','paper110':'16/8/8，110 dB','levy':'Lévy-walk'}
def Ftable(seq):
 return table(['场景','种子数','PF','Fixed','Fixed 增益','95% CI（%）','Refined','Refined 增益','95% CI（%）'],[[profiles[x],len(q(freq,profile=x,policy='PF')),f'{F(x):.3f}',f'{F(x,"Fixed"):.3f}',f'{F(x,"Fixed","gain_pct"):+.1f}%',ci(q(freq,profile=x,policy='Fixed'),'gain_pct'),f'{F(x,"Refined"):.3f}',f'{F(x,"Refined","gain_pct"):+.1f}%',ci(q(freq,profile=x,policy='Refined'),'gain_pct')] for x in seq])
def Ptable(mode):
 fields={'rr':['p50_ms','p95_ms','p99_ms','p50_ms_gain_pct','flagged','empty','empty_prbs','slot_pct','prb_pct'],'edge':['mean_ms','p95_ms','compute_ms','queue_ms','network_ms','mean_ms_gain_pct','pdr'],'periodic':['mean_ms','p50_ms','p95_ms','p99_ms','jitter_ms','pdr','goodput_mbps','flagged','empty','prb_pct']}[mode]
 names={'rr':['P50','P95','P99','P50 降幅 %','标记授权','空授权','空授权 PRB','新传时隙 %','PRB-slot %'],'edge':['平均 RTT','P95','推理','服务排队','通信剩余','均值降幅 %','交付 %'],'periodic':['均值','P50','P95','P99','抖动','交付 %','Mbit/s','标记授权','空授权','PRB-slot %']}[mode]
 return table(['UE','策略','轮数']+names,[[n,show(a),len(q(pro,mode=mode,ues=n,policy=a))]+[f'{P(mode,n,a,k):.3f}' if k=='goodput_mbps' else f'{P(mode,n,a,k):.2f}' for k in fields] for n in N for a in pa(mode)])
base='[返回总览](../RESULTS.md) · [实验方法与复跑命令](../README.md) · [逐轮指标](../processed_data/)'
tp={'rr':'请求响应','edge':'边缘推理','periodic':'周期上报'}
def best(m,n):
 col='p50_ms' if m=='rr' else 'mean_ms'
 return min(pa(m),key=lambda p:P(m,n,p,col))
def comp(m,n):
 k='p50_ms' if m=='rr' else 'mean_ms'
 return [n,tp[m],f'{P(m,n,"PF",k):.2f}',*[f'{P(m,n,p,k):.2f}' if p in pa(m) else '—' for p in ['01','11','12','21']],show(best(m,n))]
pc=table(['UE','业务','SR/PF','(0,1)','(1,1)','(1,2)','(2,1)','最低点估计'],[comp(m,n) for n in N for m in tp])
prorep=f'''# 主动上行调度实验

{base}

**1 UE 为单终端软件对照。3、5、7、9、10 UE 为 Multi-UE Extension Experiments。** 三种业务公平对待同组的 SR/PF 基线和主动策略。计时单位均为 ms。各行先在单次独立运行内计算分位数，再跨种子取均值。授权和 PRB 数按每轮全小区均值报告。最小点估计不代表显著优于其他策略。

## 1. 请求响应

每 UE 发 55 个学习包和 100 个统计包，请求负载 300 B，目标间隔 53 ms。基线关闭主动候选。学习器使用 RTT EWMA。ICMP 从外部数据网经 UPF 到 UE，Linux ping 保留逐包时间戳。论文没有给出请求间隔。每 UE 的发流起点等距错开一个请求周期的相应份额。

{Ptable('rr')}
{fig('请求响应时延与授权成本','rr_scaling')}
{fig('逐 UE 规模的 RTT 经验分布','rr_cdf')}
标记授权是已落实为 PUSCH 新传且带有主动请求标记的授权，可能与常规请求重叠。空授权只计首传、CRC 成功且用户字节为零的主动授权回报。未解码和 CRC 失败没有被判为空授权。标记数按调度事件计，空授权按回报时刻计，窗口边界可能不完全对应。空授权 PRB 是其 RB 数之和。新传时隙比例为每 UE 平均新传授权数除以上行机会数，未含重传。论文图 15 统计所有获调度时隙，两者口径不同。

## 2. 输入规模相关边缘推理

图 16 的 50 至 100 词逐整数覆盖。每个 UE 先训练两个完整随机排列，再测一个排列，各策略复用同一种子生成的英文随机词序列。使用 [Snowflake Arctic Embed XS](https://huggingface.co/Snowflake/snowflake-arctic-embed-xs/tree/d8c86521100d3556476a063fc2342036d45c106f) 的实际 ONNX 权重，逐请求执行分词、模型前向计算、取 CLS 向量和序列化。通过 UDP 返回 384 个小端 float32，共 1,536 B。按客户端端口、UE 和返回向量 SHA-256 前 16 位十六进制值匹配。没有用人工等待模拟推理。

{Ptable('edge')}
{fig('输入词数与响应时延','edge_sizes')}
{fig('UE 数与输入长度热力图','edge_heatmap')}
{fig('推理时延分解','edge_scaling')}
{fig('推理时延分布','edge_cdf')}
模型由同机共享网络命名空间中的 UE 侧服务运行，每个 UE 有独立的隧道 IP 和 UDP 监听套接字。共享 5 个工作线程、CPU 0 至 5，单次 ONNX 推理使用单线程。请求目标间隔 45 ms，上一请求未返回时该 UE 等待，230 ms 超时。计算时延包含分词和序列化，服务排队从收到报文到工作线程开始处理，通信剩余为 RTT 减去这两项，包含主机、套接字、分片和网络处理。原文未给词库、提示模板、精确输出编码、模型版本和设备算力，不能认定处理时间与论文一致。

## 3. 自主周期上报

使用 MGEN 97 包/秒，单包 300 B。原文给出了速率，没有明确上报包大小。每个 UE 丢弃前 97 个序号的预热样本，统计其后 194 个序号，最后的停止余量不计入。UE 自主发送，无下行触发。按发送和接收时间差计算交付包单向时延。抖动是同一 UE 相邻已交付包时延差的绝对值均值。交付率和有效吞吐按预定 194 个包/UE、2 s 窗口计算。

{Ptable('periodic')}
{fig('周期上报性能','periodic_scaling')}
{fig('上报时延分布','periodic_cdf')}
{fig('资源与时延权衡','periodic_cost')}

## 4. 多 UE 竞争

10 UE 下，（1,2）上报平均每轮产生 {P('periodic',10,'12','flagged'):.1f} 次带主动标记的授权，空授权 {P('periodic',10,'12','empty'):.1f} 次。同组有新传的时隙中，平均 {P('periodic',10,'12','shared_slot_pct'):.1f}% 服务了两个或更多 UE。每个终端的参与、时延、PRB 和空授权见 [pro_ue.csv](../processed_data/pro_ue.csv)。冷启动期间的额外请求按组错开，正式窗口逐个核验学习状态。资源竞争还会影响 CCE、重传和队列，不能把所有变化都归于预测误差。
'''
(R/'proactive_ul_report.md').write_text(prorep)
def groups(pr,hz):
 values=[]
 for p in pols:
  r=q(ue,profile=pr,policy=p,hz=hz)
  values.append(M(r,'ul_mbps'))
 return [profiles[pr],hz,*[f'{z:.3f}' for z in values],f'{(values[1]/values[0]-1)*100:+.1f}%',f'{M(q(ue,profile=pr,hz=hz),"srs_corr"):.3f}']
def weighted(p,m):
 a=q(mc,policy=p,moving=m)
 return sum(int(r['grants'])*int(r['mcs']) for r in a)/sum(int(r['grants']) for r in a)
freqrep=f'''# 32 UE 频率选择性调度

{base}

所有条件固定 32 UE。单位为应用层 UL 接收吞吐量 Mbit/s。比较 PF、FREQSEL-FIXED 和 FREQSEL-REFINED。每组固定信道种子与业务，在一条连续信道轨迹上切换策略。各策略的测量时长相同，开始时刻不同，前一段队列和链路自适应状态可延续。先算同种子相对 PF 的百分比，再对种子求均值及双侧 95% t 区间。区间跨零时不能认定改善方向稳定。

## 1. 同速移动

{Ftable(['v0','v1','v5','v2'])}
{fig('同速移动下的吞吐、公平性与资源','mobility')}
{fig('各移动速度的逐 UE 吞吐分布','mobility_cdf')}
{fig('新传 PRB 位置分布','prb')}
PF 组中，准静态与 5 km/h 的相邻 SRS 频域功率轮廓平均相关系数分别为 {F('v0','PF','srs_corr'):.3f} 和 {F('v5','PF','srs_corr'):.3f}。这是每次 SRS 提取的 104 个 RB 功率值经中心化后的 Pearson 相关系数，保留间隔 45 至 115 ms 的相邻样对。它反映频域轮廓的保持程度，无法直接测量实际数据时刻的完整信道估计误差。频域选择性还用同一次 SRS 的跨 RB 标准差与均值之比衡量。原始频域数据在本地 events 的 S 行，公开版本每次运行提供每个终端的第一份样本。

## 2. 混合移动

{Ftable(['paper96','paper110'])}
图 20 采用 16 个准静态、8 个 2 km/h、8 个 5 km/h UE。图 22 的五点序列只有准静态和 5 km/h 两类，端点复用同速运行。表中移动人数指 32 个 UE 中按 5 km/h 移动的个数。
{Ftable(['v0','mix8','mix16','mix24','v5'])}
{fig('移动比例与性能','mixed')}
{fig('五个移动比例的吞吐分布','mixed_cdf')}
{table(['场景','Hz','PF 每 UE','Fixed 每 UE','Refined 每 UE','Fixed 相对 PF','SRS 相关'],[groups(pr,h) for pr in ['mix16','paper96','paper110'] for h in (['0.5','16.2'] if pr=='mix16' else ['0.5','6.48','16.2'])])}
{fig('静止与移动群体','groups')}
## 3. Lévy-walk

{Ftable(['levy'])}
公开实现从暂停开始。暂停时长按截断 Pareto 分布抽取，指数 0.8，区间 30 至 300 s。移动时长为均值 60 s 的指数分布，截在 5 至 600 s，速度 5 km/h。因此每步路程为移动时长乘以 5/3.6 m/s。暂停与移动分别使用 0.5 和 16.2 Hz。源码用 UE 编号确定 Xorshift 初值，固定各 UE 轨迹。不同轮改变 CDL 种子，未人为更改移动轨迹种子。每次运行按 gNB 单调时隙时钟重建，并核对全部 32 个 UE 日志中的首段结束时刻。

{fig('32 个 UE 的状态与累计路程','levy_tracks')}
模型使用时间变换，没有二维坐标、转向角或空间边界。图以累计路程从零开始，不虚构地理位置。不同 UE 首次暂停长短不同，部分 UE 在观察窗内可能一直暂停。图示为首种子，所有轮的精确时段见 [tracks.csv](../processed_data/tracks.csv)。

{table(['状态','PF 平均 MCS','Fixed 平均 MCS','Refined 平均 MCS'],[[text,*[f'{weighted(p,j):.3f}' for p in pols]] for j,text in enumerate(['暂停','移动'])])}
{fig('按实际状态分组的 MCS 与吞吐','levy_mcs')}
{fig('信道时变与调度增益','srs_gain')}
MCS 按授权决策时刻的信道状态分类，对新传授权加权。相关系数与增益的散点只描述关联。每 UE 吞吐、Jain 指数、PRB 分配次数、SRS 样对数、调度分支计数和时隙晚点率见 [结果表](../processed_data/frequency.csv)、[每 UE 数据](../processed_data/ue.csv)、[每 PRB 数据](../processed_data/prb.csv) 和 [测量窗](../processed_data/windows.csv)。计数不能代替 CPU 周期或真实射频开销。本次没有测量芯片能耗。
'''
(R/'frequency_selective_ul_report.md').write_text(freqrep)

ss=get('srs_state')
def metric(pr,p,m,key):return M(ss,key,profile=pr,policy=p,moving=m)
srows=[]
for pr,m,txt in [('v0',0,'准静态'),('v1',1,'1 km/h'),('v2',1,'2 km/h'),('v5',1,'5 km/h'),('levy',0,'Lévy 暂停'),('levy',1,'Lévy 移动')]:
 srows.append([txt]+[f'{metric(pr,p,m,k):.3f}' for p in pols for k in ('before_ratio','next_ratio')])
late=get('late_sensitivity')
sens=[[profiles[r['profile']],r['policy'],r['flagged_rep'],r['paired_n'],f"{float(r['all_gain_pct']):+.2f}%",f"{float(r['sensitivity_gain_pct']):+.2f}%"] for r in late if r['flagged_rep']]
with (R/'frequency_selective_ul_report.md').open('a') as f:
 f.write(f'''
## 4. 把实际分配的 PRB 与前后两次 SRS 对齐

{table(['条件','PF 前','PF 后','Fixed 前','Fixed 后','Refined 前','Refined 后'],srows)}
每次新传按 UE 和决策时间找到相邻的两次 SRS。在每份快照内，实际分配区间的平均功率除以所有受测 RB 的平均功率。1 表示与全带均值相同。只保留两个快照相隔 45–115 ms 且分配区间与 SRS 有交集的授权，取交集内平均。每个种子内按授权加权，再对种子等权。移动状态根据授权时刻判断，靠近移动状态切换时两次快照可能处于不同状态。

准静态下，Fixed 选中区间在下一次 SRS 的相对功率为 {metric("v0","Fixed",0,"next_ratio"):.3f}。5 km/h 时降为 {metric("v5","Fixed",1,"next_ratio"):.3f}。这说明频域优势的持续性明显降低。但高速组的应用层吞吐仍有增益，仅靠此指标无法把吞吐差额归因于准确预测信道。此处没有把下一次 SRS 当成 PUSCH 发送瞬间的真实信道。

{fig('分配区间与前后 SRS 的对照','srs_retention')}
[逐 UE 匹配](../processed_data/srs_match.csv) · [分状态逐轮统计](../processed_data/srs_state.csv) · [分状态区间](../processed_data/srs_state_ci.csv)

## 5. 时隙晚点的敏感性检查

PF、Fixed、Refined 的晚点率中位数分别为 {'、'.join(f"{pct:.2f}%" for pct in [median(float(r['late_pct']) for r in freq if r['policy']==p) for p in pols])}。全部记录中有 {sum(float(r['late_pct'])>50 for r in freq)} 条晚点率超过 50%。这是事后诊断阈值。主表保留全部通过验收的种子。下表仅作敏感性检查，如果任一策略超过该阈值，同时移除该场景、该种子下三个策略的记录，保留其余配对。
{table(['受影响场景','策略','剔除下标','剩余配对数','原增益','诊断增益'],sens)}
[全部场景敏感性表](../processed_data/late_sensitivity.csv)。晚点计数表示时钟线程落后至少一个时隙，不能直接换算成丢包。该分析没有消除 CPU 调度偏差。
''')
pair=[]
for mode in tp:
 k='p50_ms' if mode=='rr' else 'mean_ms'
 a={'rr':'01','edge':'21','periodic':'11'}[mode]
 for n in N:
  ref=P(mode,n,'PF',k)
  row=[tp[mode],n,show(a)]
  for pol in [a,'12']:
   vals=q(pro,mode=mode,ues=n,policy=pol)
   row.extend([f"{ref-P(mode,n,pol,k):+.2f}",f"{P(mode,n,pol,k+'_gain_pct'):+.2f}",ci(vals,k+'_gain_pct')])
  pair.append(row)
with (R/'proactive_ul_report.md').open('a') as f:
 f.write(f'''
## 5. 配对改善与不确定性

请求响应比较每轮 RTT 中位数，边缘推理和上报比较每轮均值。缩短量为基线减策略，正值表示本机时延更低。每个种子内先算相对改善，再跨种子计算均值和 95% t 区间。前一组列为对应业务的论文代表配置，后一组统一列出 (1,2)。论文上报场景给出 TW=1 起表现好，N 影响较小，这里另列 (1,1) 用于观察开销。
{table(['业务','UE','代表参数','缩短 ms','降幅 %','95% CI（%）','(1,2) 缩短 ms','降幅 %','95% CI（%）'],pair)}
多 UE 的请求响应通常能从加宽授权窗口获益，但相应的空授权也增加。10 UE 下，周期上报 (1,2) 的平均 PRB-slot 占用为 {P('periodic',10,'12','prb_pct'):.2f}%，PF 为 {P('periodic',10,'PF','prb_pct'):.2f}%。如果限制额外开销，应结合前文的空授权和资源曲线选参数。绝对时延的种子级标准差、置信区间与 P99 均保存在 [逐指标统计表](../processed_data/proactive_ci.csv)。
''')
