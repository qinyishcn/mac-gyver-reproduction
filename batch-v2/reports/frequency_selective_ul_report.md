# 32 UE 频率选择性调度

[返回总览](../RESULTS.md) · [实验方法与复跑命令](../README.md) · [逐轮指标](../processed_data/)

所有条件固定 32 UE。单位为应用层 UL 接收吞吐量 Mbit/s。比较 PF、FREQSEL-FIXED 和 FREQSEL-REFINED。每组固定信道种子与业务，在一条连续信道轨迹上切换策略。各策略的测量时长相同，开始时刻不同，前一段队列和链路自适应状态可延续。先算同种子相对 PF 的百分比，再对种子求均值及双侧 95% t 区间。区间跨零时不能认定改善方向稳定。

## 1. 同速移动


| 场景 | 种子数 | PF | Fixed | Fixed 增益 | 95% CI（%） | Refined | Refined 增益 | 95% CI（%） |
|---|---|---|---|---|---|---|---|---|
| 全准静态 | 1 | 28.044 | 31.223 | +11.3% | 单次 | 28.616 | +2.0% | 单次 |
| 全 1 km/h | 1 | 28.539 | 30.709 | +7.6% | 单次 | 29.713 | +4.1% | 单次 |
| 全 5 km/h | 1 | 28.481 | 30.449 | +6.9% | 单次 | 29.960 | +5.2% | 单次 |
| 全 2 km/h（扩展） | 1 | 28.272 | 30.321 | +7.2% | 单次 | 29.753 | +5.2% | 单次 |



![同速移动下的吞吐、公平性与资源](../figures/frequency_selective_ul/mobility.png)

[下载 同速移动下的吞吐、公平性与资源 PDF](../figures/frequency_selective_ul/mobility.pdf)



![各移动速度的逐 UE 吞吐分布](../figures/frequency_selective_ul/mobility_cdf.png)

[下载 各移动速度的逐 UE 吞吐分布 PDF](../figures/frequency_selective_ul/mobility_cdf.pdf)



![新传 PRB 位置分布](../figures/frequency_selective_ul/prb.png)

[下载 新传 PRB 位置分布 PDF](../figures/frequency_selective_ul/prb.pdf)


PF 组中，准静态与 5 km/h 的相邻 SRS 频域功率轮廓平均相关系数分别为 0.956 和 0.005。这是每次 SRS 提取的 104 个 RB 功率值经中心化后的 Pearson 相关系数，保留间隔 45 至 115 ms 的相邻样对。它反映频域轮廓的保持程度，无法直接测量实际数据时刻的完整信道估计误差。频域选择性还用同一次 SRS 的跨 RB 标准差与均值之比衡量。原始频域数据在本地 events 的 S 行，公开版本每次运行提供每个终端的第一份样本。

## 2. 混合移动


| 场景 | 种子数 | PF | Fixed | Fixed 增益 | 95% CI（%） | Refined | Refined 增益 | 95% CI（%） |
|---|---|---|---|---|---|---|---|---|
| 16/8/8，96 dB | 1 | 28.225 | 30.951 | +9.7% | 单次 | 29.185 | +3.4% | 单次 |
| 16/8/8，110 dB | 1 | 4.537 | 5.137 | +13.2% | 单次 | 4.791 | +5.6% | 单次 |


图 20 采用 16 个准静态、8 个 2 km/h、8 个 5 km/h UE。图 22 的五点序列只有准静态和 5 km/h 两类，端点复用同速运行。表中移动人数指 32 个 UE 中按 5 km/h 移动的个数。

| 场景 | 种子数 | PF | Fixed | Fixed 增益 | 95% CI（%） | Refined | Refined 增益 | 95% CI（%） |
|---|---|---|---|---|---|---|---|---|
| 全准静态 | 1 | 28.044 | 31.223 | +11.3% | 单次 | 28.616 | +2.0% | 单次 |
| 8 人移动 | 1 | 28.516 | 30.824 | +8.1% | 单次 | 29.059 | +1.9% | 单次 |
| 16 人移动 | 1 | 29.344 | 30.547 | +4.1% | 单次 | 28.105 | -4.2% | 单次 |
| 24 人移动 | 1 | 28.233 | 30.493 | +8.0% | 单次 | 28.937 | +2.5% | 单次 |
| 全 5 km/h | 1 | 28.481 | 30.449 | +6.9% | 单次 | 29.960 | +5.2% | 单次 |



![移动比例与性能](../figures/frequency_selective_ul/mixed.png)

[下载 移动比例与性能 PDF](../figures/frequency_selective_ul/mixed.pdf)



![五个移动比例的吞吐分布](../figures/frequency_selective_ul/mixed_cdf.png)

[下载 五个移动比例的吞吐分布 PDF](../figures/frequency_selective_ul/mixed_cdf.pdf)



| 场景 | Hz | PF 每 UE | Fixed 每 UE | Refined 每 UE | Fixed 相对 PF | SRS 相关 |
|---|---|---|---|---|---|---|
| 16 人移动 | 0.5 | 0.895 | 0.950 | 0.876 | +6.1% | 0.955 |
| 16 人移动 | 16.2 | 0.939 | 0.960 | 0.881 | +2.2% | 0.007 |
| 16/8/8，96 dB | 0.5 | 0.861 | 0.982 | 0.917 | +14.0% | 0.956 |
| 16/8/8，96 dB | 6.48 | 0.922 | 0.967 | 0.914 | +4.9% | 0.056 |
| 16/8/8，96 dB | 16.2 | 0.885 | 0.939 | 0.899 | +6.2% | 0.003 |
| 16/8/8，110 dB | 0.5 | 0.137 | 0.167 | 0.153 | +21.8% | 0.916 |
| 16/8/8，110 dB | 6.48 | 0.146 | 0.158 | 0.148 | +8.2% | 0.054 |
| 16/8/8，110 dB | 16.2 | 0.146 | 0.149 | 0.145 | +2.2% | 0.011 |



![静止与移动群体](../figures/frequency_selective_ul/groups.png)

[下载 静止与移动群体 PDF](../figures/frequency_selective_ul/groups.pdf)


## 3. Lévy-walk


| 场景 | 种子数 | PF | Fixed | Fixed 增益 | 95% CI（%） | Refined | Refined 增益 | 95% CI（%） |
|---|---|---|---|---|---|---|---|---|
| Lévy-walk | 1 | 28.088 | 30.531 | +8.7% | 单次 | 28.914 | +2.9% | 单次 |


公开实现从暂停开始。暂停时长按截断 Pareto 分布抽取，指数 0.8，区间 30 至 300 s。移动时长为均值 60 s 的指数分布，截在 5 至 600 s，速度 5 km/h。因此每步路程为移动时长乘以 5/3.6 m/s。暂停与移动分别使用 0.5 和 16.2 Hz。源码用 UE 编号确定 Xorshift 初值，固定各 UE 轨迹。不同轮改变 CDL 种子，未人为更改移动轨迹种子。每次运行按 gNB 单调时隙时钟重建，并核对全部 32 个 UE 日志中的首段结束时刻。


![32 个 UE 的状态与累计路程](../figures/frequency_selective_ul/levy_tracks.png)

[下载 32 个 UE 的状态与累计路程 PDF](../figures/frequency_selective_ul/levy_tracks.pdf)


模型使用时间变换，没有二维坐标、转向角或空间边界。图以累计路程从零开始，不虚构地理位置。不同 UE 首次暂停长短不同，部分 UE 在观察窗内可能一直暂停。图示为首种子，所有轮的精确时段见 [tracks.csv](../processed_data/tracks.csv)。


| 状态 | PF 平均 MCS | Fixed 平均 MCS | Refined 平均 MCS |
|---|---|---|---|
| 暂停 | 21.714 | 23.275 | 22.516 |
| 移动 | 21.872 | 23.162 | 22.897 |



![按实际状态分组的 MCS 与吞吐](../figures/frequency_selective_ul/levy_mcs.png)

[下载 按实际状态分组的 MCS 与吞吐 PDF](../figures/frequency_selective_ul/levy_mcs.pdf)



![信道时变与调度增益](../figures/frequency_selective_ul/srs_gain.png)

[下载 信道时变与调度增益 PDF](../figures/frequency_selective_ul/srs_gain.pdf)


MCS 按授权决策时刻的信道状态分类，对新传授权加权。相关系数与增益的散点只描述关联。每 UE 吞吐、Jain 指数、PRB 分配次数、SRS 样对数、调度分支计数和时隙晚点率见 [结果表](../processed_data/frequency.csv)、[每 UE 数据](../processed_data/ue.csv)、[每 PRB 数据](../processed_data/prb.csv) 和 [测量窗](../processed_data/windows.csv)。计数不能代替 CPU 周期或真实射频开销。本次没有测量芯片能耗。
