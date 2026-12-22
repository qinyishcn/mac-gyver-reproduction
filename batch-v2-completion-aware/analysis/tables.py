from aggregate import *
P={(x['mode'],int(x['n']),x['policy']):x for x in rows('performance')}
E={(x['mode'],int(x['n']),x['comparison'],x['metric']):x for x in rows('effects')}
cn={'rr':'ICMP 请求响应','edge':'边缘推理','periodic':'周期自主上报'}
def num(v):return f'{float(v):.2f}' if math.isfinite(float(v)) else 'N/A'
def value(r,k):return num(r[k])
def tables():
 for m in modes:
  t=['# '+cn[m]+'的负载与配对分析','','所有时延、尾部和可靠性采用 UE 侧就绪至 gNB MAC 完整收到的口径。端到端单独列示。各项先在每次运行内计算，再取五种子的等权平均。资源、比例和一次完成用 %，时延用 ms，效率用 bit/PRB-symbol，成本用 PRB-symbol/按时完成集合。','','## 各档性能','','|UE|方案|UL 均值|P50|P95|P99|按时率|UE P5|事务均值|事务按时率|占用|空授权|一次完成|效率|成本|','|---:|:---:|'+'---:|'*13]
  for n,a in itertools.product(Ns,arms):
   r=P[m,n,a]
   t.append(f'|{n}|{a}|'+ '|'.join(value(r,k) for k in 'ul_mean ul_p50 ul_p95 ul_p99 on_time ue_p5 end_mean end_on_time util empty one efficiency cost'.split())+'|')
  t+=['','## 触发、分配与交互效应','','下表为配对差和 95% 区间，单位为 ms 或百分点。B−A 与 D−C 是主动触发效果，C−A 与 D−B 是资源分配效果，D−A 是联合变化。交互为 (D−C)−(B−A)，正的按时率交互表示主动触发下完成感知的额外改善，时延降低的方向相反。区间跨零时目前五次重复不足以确定变化方向。','','|UE|差值|按时率|均值|P95|P99|占用率|空授权率|','|---:|---|'+'---:|'*6]
  for n,c in itertools.product(Ns,['B-A','D-C','C-A','D-B','D-A','interaction']):
   r=[E[m,n,c,k] for k in 'on_time ul_mean ul_p95 ul_p99 util empty'.split()]
   t.append(f'|{n}|{c}|'+ '|'.join(value(x,'delta')+' ['+value(x,'lower')+', '+value(x,'upper')+']' for x in r)+'|')
  t+=['','## 决策证据','','多候选和资源竞争以至少一个有效候选的决策为分母。排序分歧与分配分歧是多候选时刻的同一资源图影子比较。实际一致率是所选算法影子 RB 向量与实际提交的吻合率。概率变化只统计可建模候选中 ΔP>0 的占比，时延误差是主动预测到最近就绪的绝对误差。','','|UE|方案|候选数|多候选 %|竞争 %|仅 RB 不足 %|排序分歧 %|分配分歧 %|实际一致 %|概率变化 %|预测误差 ms|PUSCH 次数|','|---:|---|'+'---:|'*10]
  for n,a in itertools.product(Ns,arms):
   r=P[m,n,a]
   t.append(f'|{n}|{a}|'+ '|'.join(value(r,k) for k in 'candidates multi competition rb_short rank_change_multi allocation_change_multi shadow_matches nonzero_gain pred_mae attempts'.split())+'|')
  (root/'docs'/f'{m}.md').write_text('\n'.join(t)+'\n')
labels=[
 ('end_p95','端到端时延 CDF','读横轴时延和纵轴已完成事务的累计比例。右尾受请求与返回两段共同影响，未收到的事务另计。'),
 ('ul_p95','上行完成时延 CDF','曲线在 10 ms 虚线处的高度反映按时完成情况。已完成但超时的集合仍保留在右尾。'),
 ('ul_mean','平均上行时延','结合图 7 判断减少的是等待首个 Grant 还是首次发射后的耗时。'),
 ('ul_p50','中位上行时延','典型样本受请求与 TDD 周期的相对相位影响。'),
 ('ul_p95','P95 上行时延','较慢的 5% 包括需要后续授权、空窗和重传的样本。'),
 ('ul_p99','P99 上行时延','分段、重传和主机迟调度都可能进入尾部，比较时同时看配对区间。'),
 ('wait_ms','上行时延组成','四个面板依次是就绪后等待授权、剩余 K2 等待、接收及后续服务、可直接观测重传等待。这里列第一项。'),
 ('fraction','截止前完成比例 CDF','横轴是截止前收到的有效字节百分比，右端跳跃表示已完整交付。低端质量对应零字节或只收到一部分。'),
 ('ue_p5','用户按时率 CDF','横轴为各 UE 的按时百分比。曲线左端用于观察最弱用户，1 UE 时每个种子只有一个观测点。'),
 ('completion','最终完成率','所有曲线重合时说明最终收齐的比例相同，不能据此推断时限达标。'),
 ('on_time','按时完整交付率','该图按最后一个有效字节判定。分段中任一必需部分迟到都会导致整集合错过预算。'),
 ('miss','错过期限比例','与图 11 互补，按 10 ms 区分按时和超时。'),
 ('ue_p5','UE 级按时率 P5','先在单轮用户分布内取低分位，检查总体均值是否掩盖部分用户的退化。'),
 ('util','上行可调度面积占用率','特殊槽的授权会按较少符号计费。重复、失败和空授权消耗的面积全部进入分子。'),
 ('empty','空授权比例','只数解码成功却无 MAC 用户 SDU 的授权，反映授权和实际缓存的错位。'),
 ('pro_empty','主动空授权比例','只在主动新传中计算。A、C 没有主动请求，缺失值为 N/A。'),
 ('empty_share','空授权资源份额','与图 15 的偏离来自每次空授权的 PRB 和符号数不同。'),
 ('efficiency','有效传输效率','固定业务规模下，增加无业务传输或过量授权会降低单位面积有效比特。'),
 ('cost','单位按时集合开销','纵轴为对数。接近零的按时率会放大成本，分母为零的重复不参与均值。'),
 ('ul_mean','资源占用与平均时延','向左下更佳。路径按 UE 数连接，避免把跨负载的曲线当成同一配置调参。'),
 ('ul_p99','资源占用与 P99','向左下更佳。额外授权可能缩短等待，无法消除长尾中的所有失败和排队。'),
 ('on_time','资源占用与按时率','向左上更佳。接近可靠性上限时，主要差异可能反映在横向资源代价。'),
 ('candidates','平均候选数','只统计有效候选非空的分配调用。主动探测会改变候选密度。'),
 ('competition','竞争发生比例','候选多于当次可发 DCI 数或需求超过 106 RB 均会计入。详细表另给仅 RB 受限的比例。'),
 ('one','单次 PUSCH 完成比例','一次传完的比例高时，后续分段调度能改变的样本会变少。'),
 ('attempts','平均每集合 PUSCH 尝试次数','计入可归属的 HARQ 尝试。多个集合共享同一授权时，各自计一次。')]
why={'rr':'300 B 回复就绪后，再等 SR 容易耗尽 10 ms；主动探测减少等待，同时引入空授权。','edge':'回复固定为 1536 B，常跨两个 IP 片。一次授权能承载多少有效数据决定是否还需等待后续机会。','periodic':'相邻上报约隔 10.31 ms。多用户的连续请求使 DCI 和可用 TDA 同时受到约束。'}
def gallery():
 t=['# 全部 78 张图与绘图数据','','A 蓝圆、B 橙方、C 绿三角、D 紫菱形。每张图有两种格式和 CSV。CDF 从左至右、从上至下为 1、3、5、7、9、10 UE。横坐标用 ms 或 %，纵坐标为累计百分比。其余图横轴为 UE 数，图 20–22 的横轴为资源占用率。误差棒或阴影为五种子点态 95% 区间。每张图下按 A/B/C/D 顺序给出 1 UE → 10 UE 的端点，时延 CDF 用 P95，完成进度用均值，用户分布用 P5。']
 for m in modes:
  t+=['','## '+cn[m],'',why[m],f'完整六档数值见[配对表]({m}.md)。']
  for i,(k,title,note) in enumerate(labels,1):
   base=next((root/'figures'/m).glob(f'{i:02d}_*.png')).stem
   path='../figures/'+m+'/'+base
   points='，'.join(f'{a} '+value(P[m,1,a],k)+' → '+value(P[m,10,a],k) for a in arms)
   t+=['',f'### {i:02d}　{title}', '', f'![{title}]({path}.png)','',note+' '+points+'。', '',f'[矢量 PDF]({path}.pdf) · [绘图 CSV]({path}.csv)']
 (root/'docs'/'GALLERY.md').write_text('\n'.join(t)+'\n')
if __name__=='__main__':tables();gallery()
