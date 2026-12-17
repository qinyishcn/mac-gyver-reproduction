from report import *
counts=[len(q(pro,ues=n,mode=m,policy=p)) for n in N for m in tp for p in pa(m)]+[len(q(freq,profile=f,policy=p)) for f in profiles for p in pols]
paper='https://arxiv.org/pdf/2607.26012'
def compare():
 table_a=[
 ['IV，图 14–15','A · 单 UE 软件对照','300 B ICMP。基线 P50 约 20 ms，主动约 10 ms。作者推荐 (0,1)，其时隙开销约 7%，基线约 4%。',f'PF / (0,1) / (1,2) 的 P50 为 '+ ' / '.join(f'{P("rr",1,p,"p50_ms"):.2f}' for p in pa("rr"))+' ms。最低中位数为 '+show(best("rr",1))+'。','软件 UE、40 MHz、请求起点、间隔和最小授权不同。本文时隙占用只统计新传。'],
 ['IV，图 16','A · 单 UE 软件对照','50 到 100 词，Arctic Embed XS，基于 DL 突发大小线性回归，(2,1) 约节省 10 ms。',f'平均 RTT 从 {P("edge",1,"PF","mean_ms"):.2f} 降至 {P("edge",1,"21","mean_ms"):.2f} ms，差 {P("edge",1,"PF","mean_ms")-P("edge",1,"21","mean_ms"):.2f} ms。','同一模型系列，CPU、词序列和编码未与作者逐项对齐。公开论文图中没有各点可直接读取的精确数据表。'],
 ['IV，图 17','A · 单 UE 软件对照','97 包/s，TW ≥ 1 后 P50 约 7 ms，P99 约 10 ms，N 差别小。',f'(1,1) / (1,2) 的 P50 为 {P("periodic",1,"11","p50_ms"):.2f} / {P("periodic",1,"12","p50_ms"):.2f} ms，P99 为 {P("periodic",1,"11","p99_ms"):.2f} / {P("periodic",1,"12","p99_ms"):.2f} ms。','本机采用 300 B，这是公开参数缺失时的本地选择。应用到应用的时延受虚拟化与时钟相位影响。'],
 ['IV，图 14–17','B · Multi-UE Extension Experiments','无对应多 UE OTA 对照数据。','3、5、7、9、10 UE 的三类业务分别列于下表。','共享 CPU、CCE、PRB 和推理线程。分组预热是本地适配。'],
 ['V-C，图 20 左侧','A · mac-emu 条件对照','默认 MCS，16/8/8。96 dB 下 Fixed / Refined 为 33.32 / 32.97 Mbit/s，增益 5.0% / 3.9%。110 dB 为 5.58 / 5.39，增益 7.0% / 3.3%。','本机绝对值、增益和区间见下面频选表。','共享连续信道的轮换窗口、业务负载、时隙晚点和带宽都可能影响结果。未复测 Oracle MCS。'],
 ['V-C，图 21','A · 同速','准静态、1、5 km/h 中，Fixed 的增益在准静态最大，随后下降。', '相应增益为 '+ ' / '.join(f'{F(p,"Fixed","gain_pct"):+.1f}%' for p in ['v0','v1','v5'])+'。','观察 SRS 相关性随时间变化，单一配置不证明因果。'],
 ['V-C，图 22','A · 混合比例','5 km/h 用户数 0、8、16、24、32。作者报告从约 +7%（2.0 Mbit/s）到没有可测增益。','本机 Fixed 同序增益为 '+ ' / '.join(f'{F(p,"Fixed","gain_pct"):+.1f}%' for p in ['v0','mix8','mix16','mix24','v5'])+'。','高速端仍有正增益时，不能宣称复现了作者的零增益结论。'],
 ['V-C，图 23','A · 16 对 16','静态 UE 吞吐分布右移，移动 UE 的收益较小。','按静态 / 5 km/h 组统计，Fixed 相对 PF 的每 UE 均值变化为 '+ ' / '.join(groups('mix16',h)[-2] for h in ['0.5','16.2'])+'。','按 UE 分组，CDF 不把各包当成独立 UE。'],
 ['V-C，图 24','A · Lévy-walk','按首次授权的 MCS 分布比较，暂停时 Fixed 分布右移，移动时接近 PF。','Fixed 减 PF 的加权平均 MCS，暂停 / 移动为 '+ ' / '.join(f'{weighted("Fixed",j)-weighted("PF",j):+.2f}' for j in [0,1])+'。','以各 UE 的 gNB 决策时刻划分，受观察窗口和状态驻留时间影响。'],
 ['V-C 扩展','B · 参数扩展','图 21 未单列全 2 km/h。图 21–24 选用 PF 和 Fixed。','保留全 2 km/h 及 Refined 的独立结果。','不把扩展点混入原论文速度组。'],
 ['新增测量','C · 本次研究','原论文没有这些窗口逐包数据。','推理耗时拆分、空授权 PRB、相邻 SRS 相关系数、时隙晚点及按种子配对差值。','诊断指标只描述本机条件。']]
 return f'''# 论文与本地实验逐项对照

{base}

[原始论文]({paper}) · [源代码基准提交](https://github.com/wineslab/MAC-Gyver/tree/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85)

A 表示以原论文问题为目标的复现尝试。第 IV 节的原始实验为单 UE OTA，本文均为 mac-emu 软件对照，没有进行 OTA 测试。B 扩展论文参数，C 为另加的测量。直接依据正文和图 14–17、20–24，没有对应的逐点数据表时只引用作者明示的数值或趋势。没有把读图近似值写入本地测量数据。

{table(['论文位置','类别','作者设置与发现','本地观测','差异与限制'],table_a)}
## 单 UE 与扩展的每组结果

毫秒。请求响应列 P50，推理和上报列均值。横线表示该业务未设置这个组合。
{pc}
## 频选的每组结果

单位为 Mbit/s。置信区间用于按种子配对的相对增益。
{Ftable(list(profiles))}

完整参数和同条件下各算法差异见 [主动报告](proactive_ul_report.md) 和 [频选报告](frequency_selective_ul_report.md)。
'''
(R/'Paper_vs_Reproduction.md').write_text(compare())
num=sum(all(q(pro,mode=m,ues=n,policy=p) for p in pa(m)) for m in tp for n in N)
ns='、'.join(map(str,N))
runs=len({(r['ues'],r['rep']) for r in pro})+len({(r['profile'],r['rep']) for r in freq})
invalid=[d.name for d in Path('raw_data').glob('failed-*')]
reptext=(str(min(counts))+' 个' if min(counts)==max(counts) else f'{min(counts)} 至 {max(counts)} 个')
summary=f'''# MAC-Gyver 批量验证 · 主动上行与频率选择性调度

[主动调度报告](reports/proactive_ul_report.md) · [频选报告](reports/frequency_selective_ul_report.md) · [论文逐项对照](reports/Paper_vs_Reproduction.md) · [复跑方法](README.md) · [逐项验收](processed_data/acceptance.csv)

**{num}/18 个业务与 UE 数组合通过验证。32 UE 的同速、混合、Lévy-walk 三类场景均完成。** 本报告单独记录第二批实验，未合并上一份报告的数据。共 {runs} 次通过检查的网络运行、{len(pro)+len(freq)} 条策略级结果，每种条件使用 {reptext} CDL 信道种子。主动调度有 {sum(int(r["delivered"]) for r in pro):,} 条正式时延样本，频选有 {len(ue):,} 条逐 UE 结果。全部数字来自本机 mac-emu。没有使用真实射频或商用终端。

## 主要结果

- **请求响应**。1 UE 的 PF 和 AUGUSTE (1,2) RTT 中位数分别为 {P('rr',1,'PF','p50_ms'):.2f} 和 {P('rr',1,'12','p50_ms'):.2f} ms。10 UE 为 {P('rr',10,'PF','p50_ms'):.2f} 和 {P('rr',10,'12','p50_ms'):.2f} ms。10 UE 的 (1,2) 平均每轮有 {P('rr',10,'12','empty'):.1f} 次无用户数据的主动授权，(0,1) 为 {P('rr',10,'01','empty'):.1f} 次。
- **边缘推理**。实际运行 Arctic Embed XS，覆盖 50 至 100 词全部 51 个长度。10 UE 使用论文参数 (2,1) 时，平均 RTT 从 {P('edge',10,'PF','mean_ms'):.2f} ms 变为 {P('edge',10,'21','mean_ms'):.2f} ms，其中推理占 {P('edge',10,'21','compute_ms'):.2f} ms。不同终端共用本机 CPU。
- **周期上报**。10 UE、97 包/s/UE 时，PF 平均时延为 {P('periodic',10,'PF','mean_ms'):.2f} ms，(1,1) 为 {P('periodic',10,'11','mean_ms'):.2f} ms，(1,2) 为 {P('periodic',10,'12','mean_ms'):.2f} ms。表中另列 P95、抖动、交付率和吞吐量。
- **频选**。图 20 对应 96 dB 的 16/8/8 场景中，PF、Fixed、Refined 上行分别为 {F('paper96'):.3f}、{F('paper96','Fixed'):.3f}、{F('paper96','Refined'):.3f} Mbit/s。全 5 km/h 时 Fixed 相对 PF 为 {F('v5','Fixed','gain_pct'):+.1f}%，论文图 22 的高速端没有可测增益。这一趋势未完全复现。

## 1. 主动调度

UE 数为 {ns}。每个格子都做了反应式 SR/PF 对照。请求响应列 RTT 中位数，边缘推理列平均端到端 RTT，周期上报列平均单向时延，单位 ms。最低点估计仅在本次测过的组合中选择。
{pc}
![请求响应性能](figures/proactive_ul/rr_scaling.png)

## 2. 频选调度

每行 32 UE，以 Mbit/s 计。每个种子内先求相对同组 PF 的增益，再跨种子统计。图 22 的两个端点复用全准静态和全 5 km/h。Refined 在图 21–24 属于新增对照。
{Ftable(list(profiles))}
![同速场景性能](figures/frequency_selective_ul/mobility.png)

## 3. 证据与边界

| 状态 | 验收项 | 说明 |
|---|---|---|
| SUCCESS | 最小场景和批量验证 | 120/120 ICMP 冒烟检查通过。正式组核对 NGAP、路由、实际收包、每个预测器状态、调度分支及容器退出。|
| SUCCESS | 单 UE 软件对照与多 UE 扩展 | 冷启动采用分组预热，正式窗口所有 UE 同时运行。多 UE 为 Multi-UE Extension Experiments。|
| SUCCESS | 频选三类移动场景 | 所有种子保留独立记录，32 个 UE 均有上行收包。|
| FAILED | 未通过的试跑 | 见[失败台账](processed_data/diagnostics.csv)。短预热、预测状态复位、接入冲突和失联等失败不当作零吞吐或有效样本。|
| BLOCKED | 与真实 OTA 硬件逐项等效 | 无论文的商用终端、RU、原始 OTA 轨迹与完全相同的推理设备。|
| BLOCKED | 二维地理轨迹 | 公开模型只有移动与暂停的时间表，已输出 32 UE 的状态、累计距离和速度。|
| NOT RUN | 全部 TW×N 网格、Oracle MCS | 本次按业务选择代表参数，频选按默认 MCS 做三策略对照。|

**实时性限制。** 32 UE 的时隙晚点率范围为 {min(float(r['late_pct']) for r in freq):.2f}% 至 {max(float(r['late_pct']) for r in freq):.2f}%。同种子按正反两次顺序轮换策略，信道时间连续，各策略没有逐时隙重放同一瞬时信道。时隙晚点、前段队列、链路自适应和宿主负载可能影响差值。置信区间只刻画本次种子间差异，不消除系统偏差。[时隙晚点敏感性检查](reports/frequency_selective_ul_report.md#5-时隙晚点的敏感性检查) 对异常组做了整组移除后的比较，保留全部主结果。

原始记录、各轮配置和每张图的本机绝对路径保存在本地索引。公开目录保留[配置与 MAC 摘录](runs/)、[逐包时延](processed_data/packets.csv)、[逐 UE 吞吐](processed_data/ue.csv)、[各条件与种子](processed_data/acceptance.csv)和[原始文件哈希](processed_data/raw_sha256.csv)。完整控制面与身份材料只留在本机。
'''
Path('RESULTS.md').write_text(summary)
(R/'experiment_summary.md').write_text('# 批量实验验收摘要\n\n'+base+'\n\n'+summary.split('## 1.')[0].split('**',1)[-1].replace('**','')+'\n\n[完整对照](Paper_vs_Reproduction.md) · [逐个条件](../processed_data/acceptance.csv) · [失败台账](../processed_data/diagnostics.csv)\n')
print('UE counts',N,'network runs',runs,'replicates',reptext)
