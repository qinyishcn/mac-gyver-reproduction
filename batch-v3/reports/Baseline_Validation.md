# 基线回归与最小验证

最终二进制先后完成 1 UE 与 5 UE 真实入网和五组周期业务。A、C 的预测器编号为 −1。B 使用原 PF。C、D 的回调名称为 completion_aware，E 为 predictive_completion_aware。运行时策略证据见 [audit.csv](../processed_data/audit.csv) 与 [mac_evidence.csv](../processed_data/mac_evidence.csv)。反向核查要求同一时隙内分配区间不相交、总量不超过预算，每个 H 首传与 G 的 RNTI、slot、起始位置和长度一一对应。

## 与第二批纵向对照

10 UE，同样按 5 个种子平均。单位 ms。第二批见[原始逐窗口表](../../batch-v2/processed_data/proactive.csv)，使用 PF 与 12 两组。

|业务|第二批 PF|本批 A|第二批 AUGUSTE 12|本批 B|
|---|---:|---:|---:|---:|
|ICMP 往返|15.80|15.72|5.96|5.95|
|周期单向|10.20|10.07|6.36|6.48|
|推理问答往返|33.79|34.25|22.80|23.03|

A 和 B 重现了第二批的时延方向和接近的量级。ICMP 的 B 相对 A 节约约 9.77 ms，符合等待 SR 和初次授权缩短的解释。这一差值还含内核与协议栈时间，不能当作独立实测的 SR/BSR 等待。跟踪实际 SR 产生、接收、BSR 构造和首个非空授权的完整分解仍是缺口。

![往返和单向延迟](../figures/baseline/latency_cdf.png)

![周期业务随用户数的变化](../figures/baseline/periodic_latency.png)

[ICMP 分位数](../figures/baseline/rr_latency.png) · [真实模型问答](../figures/baseline/edge_latency.png) · [AI 扩展](../figures/baseline/ai10_latency.png)
