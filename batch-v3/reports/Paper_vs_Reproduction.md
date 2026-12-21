# 两篇论文与实际系统的差异

[MAC-Gyver 第四节](https://arxiv.org/pdf/2607.26012)把主动候选与分配解耦。B 沿用这一结构。原论文包含实体无线平台的主动上行测量，本地只运行 FAPI MAC-EMU。多 UE、额外截止时间、轮转保护、混合上行业务和联合评分均属于本地研究。

[完成感知论文第二至四节](https://arxiv.org/pdf/2608.05537)使用下行 Sionna InH，12 个传输点、1 ms 时隙、30 个每块 12 × 240 kHz 的 RB、3 km/h 和每次 10 s、200 个独立重复。本地为单小区 30 kHz、106 PRB、0.5 ms 的 TDD 上行，5 个种子，测量时长见[方法](../METHODS.md)。本地 30 PRB 与原文 30 RB 不等价。保留论文的 VR/CG 300 Mbps 压力组并另做缩放。没有复刻 DAPF、Progress-aware、Rate Debt 等下行策略，A–E 的排名仅适用于本项目。

|原图|本地对应证据|可比边界|
|---|---|---|
|Fig.1 三用户传输进度|[固定截取三个用户](../figures/xr/progress.png)|8 UE，60% 输入，种子 0，首个统计集合，按实际分片接收进度作图。未模拟论文的四 RB 玩具例子|
|Fig.2 资源与 VR、CG 完成率|[分类扫描](../figures/xr/classes.png)|固定 8 UE 和 60% 输入。论文 VR 在约 30 RB 达标，本地 30 PRB 五组均未按期交付|
|Fig.3 可靠性分布|[每 UE 经验分布](../figures/xr/user_cdf.png)|选 60 PRB 展示非全零分布，另保留 30 PRB 原始点，未达到论文两类业务同时可靠的结论|
|Fig.4 交付时延分布|[同图下排](../figures/xr/user_cdf.png)|截止前完成的集合累计数除以全部生成数，曲线末端即 TSR，未收齐不会被静默剔除|

![三个真实 UE 的接收进度](../figures/xr/progress.png)
