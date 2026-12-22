# 从下行模型到可执行的上行指标

依据 [Lyapunov-Based Completion-Aware Scheduling for PDU Set-Based Real-Time XR Traffic](https://arxiv.org/pdf/2608.05537) 第 II、III 节和表 I、II。文件校验见 [papers.sha](../provenance/papers.sha)。为方便阅读，表内省略 UE 下标 k 和共同的时间下标 t。方括号加号表示向零截断，横线表示长时间平均。各式均为数学转写。

## 推导和实现

|式|原式|含义|下行假设|上行适配|变量|函数或位置|
|---|---|---|---|---|---|---|
|1|Q′ = [Q−u−d]⁺ + a|物理积压|过期直接丢弃，FIFO|用已到达集合减去确认字节重建，物理积压保留超时数据|set, backlog|ca_drain、ca_segment、make_bid|
|2|u = min(Q,g(α,r))|实际服务|已知可用数据|估计使用离散 TBS，实际按 CRC 成功的业务区间去重|done, seen|ca_mark、ca_segment|
|3|C̄ ≥ η Ā|长期按时完成约束|已知每批到达和截止|用真实首片与最后去重字节计数，不对预测计费|total, at, done|ca_drain、ca_segment|
|4a–d|min f̄，f=Σα，满足式 3、Σα≤Rtot、α 为非负整数|尽量少用 RB|同槽资源同质|对单个目标 TDA 的候选整数分配，额外受 CCE、PHR、HARQ 限制|limit, max_num_ue|allocate_ca、commit_ul_alloc|
|5|Z′=[Z+η A−C]⁺|可靠性欠账|每槽更新|到达加 η，按时完成减 1，事件级顺序更新。同槽到达和完成交错时与统一截断存在边界差异|z|ca_z|
|6|L(Θ)=½Σ(wZ Z²+wQ Q²)|二次势函数|两个队列可观测|以集合数和 kbit 代入对应项|z, backlog|ca_score 中的系数来源|
|7|Δ=E[L(Θ′)−L(Θ) ∣ Θ]|条件漂移|按槽求期望|用于推导，不在线计算下一槽真实值|同上|无额外执行步骤|
|8|Δ≤Γ+wZΣ Z E[ηA−C]+wQΣ Q E[a−u−d]|平方项有界后的漂移界|到达和丢弃与当槽分配解耦|沿用决策相关项，实际超期积压使原稳定性证明不能直接迁移|Z,Q|推导到式 9|
|9a–c|min VΣα−wZΣZ E[C]−wQΣQ E[u]，沿用整数与总量约束|漂移加代价|每槽独立|对未来 PUSCH 求值，约束通过原分配流水线检查|score|make_bid、allocate_ca|
|10|E[u]≈αr|线性服务近似|缓存足够|用候选 m 对应的离散净容量除以 m，近似为割线速率|cap, eval_rb|kbytes、nr_compute_tbs|
|11|P(α)=Φ((ρ(α)−1)/σ)|截止前完成概率|剩余窗口内高斯服务|化简为 Φ((cap+μ−L*)/√v)，零方差直接比较|p0, p1|ca_prob|
|12|ρ(α)=(B−L+αr+T·s·r)/B|已完成、当前和未来服务|同质未来时隙，s 为每槽平均 RB|L* 从真实剩余量扣除在途估计，μ=Σ sⱼ·hⱼ·r̂，目标 PUSCH 只计一次|need, held, mu|make_bid、geometry|
|13|σ=s√(T Var(r))/B|未来传输不确定性|跨槽独立|v=Σ (sⱼhⱼ)² Var(r̂)，σ=√v/B，异质 TDA|var, rate|ca_grant、make_bid|
|14|J(α)=Vα−wZ Z P(α)−wQ Qαr|单个用户的目标|连续近似|以 0 与 m 两点求差，不求导优化|p0, p1, cap|ca_score|
|15|M=(J(0)−J(m))/m=wZ ZG+wQ Qr−V|单位 RB 优先级|m=min(⌈L/r⌉,Rtot)|m 由 nr_find_nb_rb 求出，包含最小授权和功率约束|score, rb|make_bid、cmp|
|16|G=(P(m)−P(0))/m|单位资源的概率增益|可完成概率随分配不减|概率之差与单位增益分别输出|delta, gain_per_rb|ca_score、parse.py|
|17|G=P′(ξ)，0<ξ<m|中值定理解释|连续可微|离散 TBS 上保留差商|同上|解释项|
|18|wZ ZG=wZ Z·(r/B)·exp(−(ρ(ξ)−1)²/(2σ²))/(√(2π)σ)|概率质量接近截止阈值时增益较高|高斯密度，σ>0|解释敏感度，零方差或最后一次机会直接比较，不计算密度|p0, p1|ca_prob|

实现文件为 [ca_math.h](../source/ca_math.h)、[ca_state.h](../source/ca_state.h)、[ca_policy.h](../source/ca_policy.h)。概率区间为 0–1，报告的可靠性用百分数。B、L、cap、μ 用字节，v 用字节²，r̂ 是每 PRB-symbol 的字节数，h 是 PUSCH 符号数。20 槽一帧，每槽 0.5 ms，SFN 周期 20,480 槽。时间戳为 Unix 秒，预算和时延统一转为 ms。

## 权重和边界

原文用 bit 描述 Q，给出 wZ=1、wQ=V=0.01。本实验沿用数值，物理队列和服务速率在式 15 中均用十进制 kbit，每字节为 0.008 kbit。wQ 的单位相应为每平方 kbit 的目标权重，V 是每 RB 的代价，Z 按集合计。相对于直接把 bit 代入并保持权重数值，这将物理项乘以 10⁻⁶。此选择影响绝对优先级和正值门限，不能当成原论文相同量纲的数值复现。目标 η 统一设 0.95，不保证实际达到。

先按原要求处理重传。正 M 组优先，组内按 M 降序，资源紧张时可部分服务。无正收益的有效候选保留原最小授权，保证 SR/BSR 和主动探测能持续工作。有缓存但剩余时间已小于 K2 加接收余量时退出概率优化，按剩余需求尽力清队。未知数据按 BSR 或最小授权处理。仅有已被在途容量覆盖的真实数据时暂缓。以上均为上行适配，原论文只分配正指标用户。单用户时仍能通过 RB 数改变尾部时延。离散容量阶梯或饱和时两端概率可能相同，M 仍含物理项和成本项。

原文表 I、II 的 Sionna 下行系统为 12 个顶置点、3.5 GHz、1 ms 槽、30 RB、4 VR 和 4 CG、3 km/h、每次 10 秒。120 帧/s 下 VR 为 375 kbit、10 ms、目标 0.98，CG 为 250 kbit、50 ms、目标 0.95。本实验采用指定的三个小业务和 OAI 实际上行配置。论文中的 XR 数字用于界定外推范围，未产生额外实验组。
