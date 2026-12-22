# 接口、调度链与验证边界

依据 [MAC-Gyver 论文](https://arxiv.org/pdf/2607.26012)、[上游固定提交](https://github.com/wineslab/MAC-Gyver/tree/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85) 和 [batch-v2](../../batch-v2/README.md)。仅从本机 batch-v2 完整工程复制，增量代码由 [install.py](../scripts/install.py) 注入。先决条件为单 gNB、单波束、每 UE 一个 AM DRB、18 位 RLC SN、未开启上行 SDAP 头和 DRB 完整性、IPv4、30 kHz。常量不可直接用于其他配置。

## 两维独立配置

```mermaid
flowchart TD
 I["UE 的 DRB 到达 / 已确认分段"] --> S["维护已发生的集合状态"]
 S --> T["到调度时钟，按原接口判断准入"]
 T --> R["Reactive，SR / BSR / 活动定时器"]
 T --> P["AUGUSTE，原生条件或预测窗口"]
 R --> A["A，原 PF"]
 P --> B["B，原 PF"]
 R --> C["C，真实集合的完成概率与可靠性欠账"]
 P --> D["D，真实集合优先，必要时用临时预测"]
 A --> G["验证 CCE，发出 DCI 及 UL Grant"]
 B --> G
 C --> G
 D --> G
 G --> H["K2 后 UE 发 PUSCH"]
 H --> X["CRC 成功后按 RLC 段去重，失败走 HARQ"]
 X --> S
```

图中先更新状态表示时间顺序。生成候选时不读取集合队列。B、D 使用同一 AUGUSTE 函数与参数，A、C 只禁用主动请求。A、B 都执行原 PF，四条路径都执行相同的观测及影子计算。切换只发生在帧首，清空策略私有历史、虚拟队列、集合索引、在途估计、PF 速率及当前计数。每个网络分组内复用接入连接，真实链路自适应、RLC 和 HARQ 状态保留，利用排空、预热及轮换降低次序影响。

|位置，未注明目录的文件均在 openair2/LAYER2/NR_MAC_gNB|本次使用方式|
|---|---|
|gNB_scheduler.c，gNB_dlsch_ulsch_scheduler。nr_sched_registries.h|每帧读 control 的序号、预测器、TW、N、分配策略。通过 ul_rb_alloc_lookup 选 proportional_fair 或 completion_aware，注册宏在 ca_policy.h|
|gNB_scheduler_uci.c 的 SR 检测。nr_radio_config.c 的 set_SR_periodandoffset|SR 仅表示请求。当前第一上行槽索引小于 10，30 kHz 分支为 sl10，即每 5 ms|
|gNB_scheduler_ulsch.c 的 nr_process_mac_pdu、estimate_ul_buffer_short_bsr / long_bsr、nr_UE_is_to_be_scheduled|SR、LCG 量化 BSR、已调度量和不活跃条件。PHR 由 MAC CE 更新，功率余量只限制 MCS 和 RB。HARQ 在 handle_nr_ul_harq 更新|
|gNB_scheduler_auguste.c 的 auguste_on_dl_tx、auguste_on_ul_grant_result、auguste_prediction、auguste_should_add_ul_candidate|从 DL 发送及 UL 接收事件学习。ICMP 用 RTT EWMA，MGEN 用到达间隔 EWMA，系数 0.7、20 个样本。推理用下行字节与返回时间回归，跳过 10 个事件后要求 60 个样本。最小包门限 200 字节。学习阶段超过 3 个 UE 时分组轮转|
|gNB_scheduler_ulsch.c 的 nr_ulsch_preprocessor → collect_ul_candidates → nr_ul_schedule|先 HARQ，再判定原生请求或 dApp 请求。选择层数、TDA、MCS，按波束进入 ca_dispatch。每个目标槽重新收集|
|gNB_scheduler_ulsch_default_policies.c 的 nr_ul_proportional_fair、ul_pf_weight|按估计传输能力与历史速率计算 PF，重传、未知数据最小授权、有积压数据分三轮。原函数体未替换|
|ca_policy.h 的 make_bid、allocate_ca。gNB_scheduler_ulsch.c 的 nr_ul_check_phr、commit_ul_alloc、post_process_ulsch|CA 按公式求分数和离散需求，复用 CCE、资源图与功率检查。写 H 时保存授权，原 G 事件仍用于核对新传|
|openair2/MAC_EMULATOR/macemu_ue.c、macemu_gnb.c|T 记录 UE 调用发送的时间和 UCI。接收端按 HARQ 顺序处理，macemu_gnb_deliver_pusch 使用当前帧与消息槽，跨帧会偏一帧。按 RNTI 和尚未反馈的 HARQ 进程回取目标槽，F 最后一列保留原始报告槽。超时会合成失败反馈|
|scripts/common.py、run.py、workloads.py、edge.py|Docker 启停、UE 隧道路由、轮换、预热、ICMP / MGEN、模型推理、落盘。保留原始 G、U、L、C 与 MGSTAT 便于追查|

(1,2) 的 1 是前后各一个 **TDD 周期**，2 是每个合格周期最后两槽。当前每周期 10 槽，满足窗口的是索引 8、9。学习阶段不受此窗口约束。失去预测时回学习。继承 AUGUSTE_ENABLE_FALLBACK=0，连续未命中次数回退未开启。论文推理图中也讨论其他窗口，此处只执行统一 (1,2)。在预测器给出的目标到达槽不晚于当前目标 PUSCH、没有真实积压和在途覆盖、存在历史大小时，D 用上次相同业务的总量和预测时间构造临时 HOL。没有向 Z 写入临时到达。每次计算重新查真实队列，临时状态不会在真实集合到达后保留。无可用预测或预测太早而无真实集合时按控制需求回退。统计中的 fallback 只计已下发主动新传且 kind=0 的授权。

## 业务信息接口

|量|可见性、来源与更新|精度及约束|
|---|---|---|
|RNTI、SR、BSR、PHR、MCS、HARQ、TDA|原 MAC。接收控制信息或组装候选时更新|BSR 不提供集合边界。SR 不提供大小。调度时间不代表业务到达|
|集合标识与边界、大小、到达|实验接口。UE 的 nr_pdcp_oai_api.c 在 DRB 处理成功后，ca_tx.h 取真实 IPv4 首片，经同网络命名空间 UDP loopback 38472 发到 gNB|以协议栈入口为就绪代理，包含应用到 PDCP 的短暂差异。时间戳 CLOCK_REALTIME，秒保留九位小数，不代表纳秒测量精度。gNB 每槽及分配前非阻塞读取，I 包含两端时间，统计实际接口等待|
|有效字节|成功 MAC SDU 的 RLC AM 首段按密文前缀核对 UE 对应的 PDCP COUNT。短段按 18 位序号及可见前缀，后续段按 SN、SO 对应|同一 DRB 连续一对一映射假设。首片扣 PDCP、IP、UDP/ICMP 等头，后片按 IP 片偏移恢复。逐字节位图去重，分段、多集合共 TB、重复段和超时后续传均保留。只测到 gNB 成功 MAC 接收，不能据此证明应用成功解码|
|在途、待调度、过期|实验估计。每 HARQ PID 暂记 max(TBS−52,0)，收到反馈清除。在计算时只计目标不早于当前 DCI 前 4 槽的记录|FIFO 预占，可短暂高估或低估。已发未确认不改 done。真实 remaining=total−done，优化用 remaining_after_held。过期集合继续排队，最多扫描最近 64 个集合、500 ms，未实际删除 UE 数据|
|Deadline、按时完成、Z|首片到达加 10 ms，首次填满位图时按接收时钟判定。Z 每用户每窗清零|常量见 design.json。IP 分片共享一个集合。CRC 失败、重复成功与预测均不产生重复完成|
|到达、未来速率、资源预测|仅当前和历史信息，式 11–16 见公式文档|不读取离线结果或未来 CQI。临时预测是 MAC 事件时间近似，和 PDCP 到达层次不同|

本地通知未模拟空口信令负载、上报失败、排队或实际协议时延。PF 不用这些信息决策。日志中 “?” 代表不能归入三类业务的 DRB 段，保留计数，可能是后台流量或关联失败。应用收发与 MAC 完成分别计数。按 UE、策略、业务、重复编号和应用 ID 关联，ICMP 用 echo 序号、MGEN 用序列号、推理用本次客户端端口。推理 1536 B 对应 1472 B 和 64 B 两个 IPv4 片的有效区间。日志不保存明文模型向量。

## 时间线与能力

每次计算用实际 DCI 和目标槽的模 20480 差。当前 PUSCH 占用 K2×0.5 ms，加 0.5 ms 接收处理余量。仅对严格晚于当前目标且仍可按时接收的未来槽，枚举 DL 侧可达的 K2 及可用 UL TDA。geometry 用单波束当前 VRB 图逐项扣除已知占用，选择剩余 PRB-symbol 最大的一个 TDA。仅在有 UL 符号时纳入特殊槽。未来按当前有效候选均分，向下取整，受当前功率上限约束，低于最小授权则跳过。未来尚未决定的重传和新竞争无法提前扣掉。估计采用历次授予净容量/(RB×符号) 的指数均值与方差，更新权重 0.15，冷启动用本次容量。该近似不等于实际成功速率，存在空授权偏差、跨槽相关性和预测偏乐观风险。

当前 m 用实际调制阶数、码率、层数、DMRS、符号和 PHR 建议调用 nr_find_nb_rb，容量用 nr_compute_tbs。小包暂留 52 B，超过 1450 B 留 88 B，覆盖协议头和部分 CE 的工程余量，不保证一次完成。T 记录 UCI HARQ-ACK 位数。模拟器将 UCI 作为额外标记发送，未独立模拟其编码与物理打孔，TBS 与原 OAI 一致，未二次扣除 UCI。离线线性参考为 min(156,12h−DMRS)·Qm·R·层数·m/(10240·8) 字节，linear_mae 是相对离散 TBS 的平均绝对误差（字节）。预测值只用于排序与定量，不用于确认业务进度。
