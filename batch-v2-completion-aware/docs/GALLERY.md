# 全部 78 张图与绘图数据

A 蓝圆、B 橙方、C 绿三角、D 紫菱形。每张图有两种格式和 CSV。CDF 从左至右、从上至下为 1、3、5、7、9、10 UE。横坐标用 ms 或 %，纵坐标为累计百分比。其余图横轴为 UE 数，图 20–22 的横轴为资源占用率。误差棒或阴影为五种子点态 95% 区间。每张图下按 A/B/C/D 顺序给出 1 UE → 10 UE 的端点，时延 CDF 用 P95，完成进度用均值，用户分布用 P5。

## ICMP 请求响应

300 B 回复就绪后，再等 SR 容易耗尽 10 ms。主动探测减少等待，同时引入空授权。
完整六档数值见[配对表](rr.md)。

### 01　端到端时延 CDF

![端到端时延 CDF](../figures/rr/01_end_cdf.png)

读横轴时延和纵轴已完成事务的累计比例。右尾受请求与返回两段共同影响，未收到的事务另计。 A 21.10 → 20.67，B 8.97 → 9.72，C 19.90 → 20.16，D 8.97 → 9.47。

[矢量 PDF](../figures/rr/01_end_cdf.pdf) · [绘图 CSV](../figures/rr/01_end_cdf.csv)

### 02　上行完成时延 CDF

![上行完成时延 CDF](../figures/rr/02_ul_cdf.png)

曲线在 10 ms 虚线处的高度反映按时完成情况。已完成但超时的集合仍保留在右尾。 A 20.25 → 19.62，B 8.17 → 9.00，C 18.96 → 19.20，D 8.17 → 8.98。

[矢量 PDF](../figures/rr/02_ul_cdf.pdf) · [绘图 CSV](../figures/rr/02_ul_cdf.csv)

### 03　平均上行时延

![平均上行时延](../figures/rr/03_ul_mean.png)

结合图 7 判断减少的是等待首个 Grant 还是首次发射后的耗时。 A 15.59 → 15.22，B 5.05 → 5.32，C 15.00 → 14.30，D 5.05 → 5.27。

[矢量 PDF](../figures/rr/03_ul_mean.pdf) · [绘图 CSV](../figures/rr/03_ul_mean.csv)

### 04　中位上行时延

![中位上行时延](../figures/rr/04_ul_p50.png)

典型样本受请求与 TDD 周期的相对相位影响。 A 14.79 → 16.49，B 4.46 → 4.40，C 14.03 → 13.91，D 4.46 → 4.42。

[矢量 PDF](../figures/rr/04_ul_p50.pdf) · [绘图 CSV](../figures/rr/04_ul_p50.csv)

### 05　P95 上行时延

![P95 上行时延](../figures/rr/05_ul_p95.png)

较慢的 5% 包括需要后续授权、空窗和重传的样本。 A 20.25 → 19.62，B 8.17 → 9.00，C 18.96 → 19.20，D 8.17 → 8.98。

[矢量 PDF](../figures/rr/05_ul_p95.pdf) · [绘图 CSV](../figures/rr/05_ul_p95.csv)

### 06　P99 上行时延

![P99 上行时延](../figures/rr/06_ul_p99.png)

分段、重传和主机迟调度都可能进入尾部，比较时同时看配对区间。 A 20.96 → 23.78，B 9.77 → 12.01，C 18.99 → 19.47，D 9.56 → 11.46。

[矢量 PDF](../figures/rr/06_ul_p99.pdf) · [绘图 CSV](../figures/rr/06_ul_p99.csv)

### 07　上行时延组成

![上行时延组成](../figures/rr/07_stages.png)

四个面板依次是就绪后等待授权、剩余 K2 等待、接收及后续服务、可直接观测重传等待。这里列第一项。 A 9.86 → 8.97，B 2.34 → 2.40，C 9.96 → 9.83，D 2.35 → 2.41。

[矢量 PDF](../figures/rr/07_stages.pdf) · [绘图 CSV](../figures/rr/07_stages.csv)

### 08　截止前完成比例 CDF

![截止前完成比例 CDF](../figures/rr/08_fraction_cdf.png)

横轴是截止前收到的有效字节百分比，右端跳跃表示已完整交付。低端质量对应零字节或只收到一部分。 A 1.27 → 15.32，B 99.20 → 96.92，C 0.07 → 6.80，D 99.25 → 97.76。

[矢量 PDF](../figures/rr/08_fraction_cdf.pdf) · [绘图 CSV](../figures/rr/08_fraction_cdf.csv)

### 09　用户按时率 CDF

![用户按时率 CDF](../figures/rr/09_ue_cdf.png)

横轴为各 UE 的按时百分比。曲线左端用于观察最弱用户，1 UE 时每个种子只有一个观测点。 A 0.59 → 0.04，B 99.17 → 92.31，C 0.07 → 0.94，D 99.24 → 94.27。

[矢量 PDF](../figures/rr/09_ue_cdf.pdf) · [绘图 CSV](../figures/rr/09_ue_cdf.csv)

### 10　最终完成率

![最终完成率](../figures/rr/10_completion.png)

所有曲线重合时说明最终收齐的比例相同，不能据此推断时限达标。 A 100.00 → 100.00，B 100.00 → 100.00，C 100.00 → 100.00，D 100.00 → 100.00。

[矢量 PDF](../figures/rr/10_completion.pdf) · [绘图 CSV](../figures/rr/10_completion.csv)

### 11　按时完整交付率

![按时完整交付率](../figures/rr/11_on_time.png)

该图按最后一个有效字节判定。分段中任一必需部分迟到都会导致整集合错过预算。 A 0.59 → 5.43，B 99.17 → 96.84，C 0.07 → 4.13，D 99.24 → 97.65。

[矢量 PDF](../figures/rr/11_on_time.pdf) · [绘图 CSV](../figures/rr/11_on_time.csv)

### 12　错过期限比例

![错过期限比例](../figures/rr/12_miss.png)

与图 11 互补，按 10 ms 区分按时和超时。 A 99.41 → 94.57，B 0.83 → 3.16，C 99.93 → 95.87，D 0.76 → 2.35。

[矢量 PDF](../figures/rr/12_miss.pdf) · [绘图 CSV](../figures/rr/12_miss.csv)

### 13　UE 级按时率 P5

![UE 级按时率 P5](../figures/rr/13_ue_p5.png)

先在单轮用户分布内取低分位，检查总体均值是否掩盖部分用户的退化。 A 0.59 → 0.04，B 99.17 → 92.31，C 0.07 → 0.94，D 99.24 → 94.27。

[矢量 PDF](../figures/rr/13_ue_p5.pdf) · [绘图 CSV](../figures/rr/13_ue_p5.csv)

### 14　上行可调度面积占用率

![上行可调度面积占用率](../figures/rr/14_util.png)

特殊槽的授权会按较少符号计费。重复、失败和空授权消耗的面积全部进入分子。 A 0.16 → 1.74，B 2.00 → 20.02，C 1.11 → 9.62，D 1.54 → 16.00。

[矢量 PDF](../figures/rr/14_util.pdf) · [绘图 CSV](../figures/rr/14_util.csv)

### 15　空授权比例

![空授权比例](../figures/rr/15_empty.png)

只数解码成功却无 MAC 用户 SDU 的授权，反映授权和实际缓存的错位。 A 0.00 → 0.74，B 74.70 → 72.75，C 0.01 → 12.51，D 70.60 → 69.40。

[矢量 PDF](../figures/rr/15_empty.pdf) · [绘图 CSV](../figures/rr/15_empty.csv)

### 16　主动空授权比例

![主动空授权比例](../figures/rr/16_pro_empty.png)

只在主动新传中计算。A、C 没有主动请求，缺失值为 N/A。 A N/A → N/A，B 72.29 → 71.47，C N/A → N/A，D 67.48 → 67.36。

[矢量 PDF](../figures/rr/16_pro_empty.pdf) · [绘图 CSV](../figures/rr/16_pro_empty.csv)

### 17　空授权资源份额

![空授权资源份额](../figures/rr/17_empty_share.png)

与图 15 的偏离来自每次空授权的 PRB 和符号数不同。 A 0.00 → 0.73，B 73.75 → 72.06，C 0.00 → 4.29，D 68.94 → 68.14。

[矢量 PDF](../figures/rr/17_empty_share.pdf) · [绘图 CSV](../figures/rr/17_empty_share.csv)

### 18　有效传输效率

![有效传输效率](../figures/rr/18_efficiency.png)

固定业务规模下，增加无业务传输或过量授权会降低单位面积有效比特。 A 48.77 → 43.82，B 3.75 → 3.81，C 6.73 → 7.92，D 4.84 → 4.76。

[矢量 PDF](../figures/rr/18_efficiency.pdf) · [绘图 CSV](../figures/rr/18_efficiency.csv)

### 19　单位按时集合开销

![单位按时集合开销](../figures/rr/19_cost.png)

纵轴为对数。接近零的按时率会放大成本，分母为零的重复不参与均值。 A 6806.42 → 1025.82，B 649.32 → 650.88，C 420622.33 → 7431.82，D 500.12 → 515.93。

[矢量 PDF](../figures/rr/19_cost.pdf) · [绘图 CSV](../figures/rr/19_cost.csv)

### 20　资源占用与平均时延

![资源占用与平均时延](../figures/rr/20_ul_mean_tradeoff.png)

向左下更佳。路径按 UE 数连接，避免把跨负载的曲线当成同一配置调参。 A 15.59 → 15.22，B 5.05 → 5.32，C 15.00 → 14.30，D 5.05 → 5.27。

[矢量 PDF](../figures/rr/20_ul_mean_tradeoff.pdf) · [绘图 CSV](../figures/rr/20_ul_mean_tradeoff.csv)

### 21　资源占用与 P99

![资源占用与 P99](../figures/rr/21_ul_p99_tradeoff.png)

向左下更佳。额外授权可能缩短等待，无法消除长尾中的所有失败和排队。 A 20.96 → 23.78，B 9.77 → 12.01，C 18.99 → 19.47，D 9.56 → 11.46。

[矢量 PDF](../figures/rr/21_ul_p99_tradeoff.pdf) · [绘图 CSV](../figures/rr/21_ul_p99_tradeoff.csv)

### 22　资源占用与按时率

![资源占用与按时率](../figures/rr/22_on_time_tradeoff.png)

向左上更佳。接近可靠性上限时，主要差异可能反映在横向资源代价。 A 0.59 → 5.43，B 99.17 → 96.84，C 0.07 → 4.13，D 99.24 → 97.65。

[矢量 PDF](../figures/rr/22_on_time_tradeoff.pdf) · [绘图 CSV](../figures/rr/22_on_time_tradeoff.csv)

### 23　平均候选数

![平均候选数](../figures/rr/23_candidates.png)

只统计有效候选非空的分配调用。主动探测会改变候选密度。 A 1.00 → 1.81，B 1.00 → 2.07，C 1.00 → 1.55，D 1.00 → 2.03。

[矢量 PDF](../figures/rr/23_candidates.pdf) · [绘图 CSV](../figures/rr/23_candidates.csv)

### 24　竞争发生比例

![竞争发生比例](../figures/rr/24_competition.png)

候选多于当次可发 DCI 数或需求超过 106 RB 均会计入。详细表另给仅 RB 受限的比例。 A 0.00 → 0.12，B 0.00 → 0.74，C 0.00 → 25.12，D 0.00 → 0.47。

[矢量 PDF](../figures/rr/24_competition.pdf) · [绘图 CSV](../figures/rr/24_competition.csv)

### 25　单次 PUSCH 完成比例

![单次 PUSCH 完成比例](../figures/rr/25_one.png)

一次传完的比例高时，后续分段调度能改变的样本会变少。 A 40.00 → 32.26，B 95.26 → 91.44，C 49.95 → 59.31，D 96.09 → 92.78。

[矢量 PDF](../figures/rr/25_one.pdf) · [绘图 CSV](../figures/rr/25_one.csv)

### 26　平均每集合 PUSCH 尝试次数

![平均每集合 PUSCH 尝试次数](../figures/rr/26_attempts.png)

计入可归属的 HARQ 尝试。多个集合共享同一授权时，各自计一次。 A 1.64 → 1.74，B 1.05 → 1.09，C 1.50 → 1.44，D 1.04 → 1.07。

[矢量 PDF](../figures/rr/26_attempts.pdf) · [绘图 CSV](../figures/rr/26_attempts.csv)

## 边缘推理

回复固定为 1536 B，常跨两个 IP 片。一次授权能承载多少有效数据决定是否还需等待后续机会。
完整六档数值见[配对表](edge.md)。

### 01　端到端时延 CDF

![端到端时延 CDF](../figures/edge/01_end_cdf.png)

读横轴时延和纵轴已完成事务的累计比例。右尾受请求与返回两段共同影响，未收到的事务另计。 A 40.06 → 43.40，B 21.51 → 31.45，C 33.01 → 38.85，D 24.01 → 30.02。

[矢量 PDF](../figures/edge/01_end_cdf.pdf) · [绘图 CSV](../figures/edge/01_end_cdf.csv)

### 02　上行完成时延 CDF

![上行完成时延 CDF](../figures/edge/02_ul_cdf.png)

曲线在 10 ms 虚线处的高度反映按时完成情况。已完成但超时的集合仍保留在右尾。 A 22.57 → 23.57，B 5.39 → 11.42，C 15.95 → 18.89，D 8.22 → 9.90。

[矢量 PDF](../figures/edge/02_ul_cdf.pdf) · [绘图 CSV](../figures/edge/02_ul_cdf.csv)

### 03　平均上行时延

![平均上行时延](../figures/edge/03_ul_mean.png)

结合图 7 判断减少的是等待首个 Grant 还是首次发射后的耗时。 A 15.54 → 16.92，B 2.81 → 5.43，C 10.85 → 12.09，D 3.32 → 5.13。

[矢量 PDF](../figures/edge/03_ul_mean.pdf) · [绘图 CSV](../figures/edge/03_ul_mean.csv)

### 04　中位上行时延

![中位上行时延](../figures/edge/04_ul_p50.png)

典型样本受请求与 TDD 周期的相对相位影响。 A 16.41 → 17.38，B 2.79 → 4.83，C 11.22 → 12.13，D 2.78 → 4.71。

[矢量 PDF](../figures/edge/04_ul_p50.pdf) · [绘图 CSV](../figures/edge/04_ul_p50.csv)

### 05　P95 上行时延

![P95 上行时延](../figures/edge/05_ul_p95.png)

较慢的 5% 包括需要后续授权、空窗和重传的样本。 A 22.57 → 23.57，B 5.39 → 11.42，C 15.95 → 18.89，D 8.22 → 9.90。

[矢量 PDF](../figures/edge/05_ul_p95.pdf) · [绘图 CSV](../figures/edge/05_ul_p95.csv)

### 06　P99 上行时延

![P99 上行时延](../figures/edge/06_ul_p99.png)

分段、重传和主机迟调度都可能进入尾部，比较时同时看配对区间。 A 24.14 → 26.53，B 5.85 → 15.64，C 17.20 → 22.98，D 10.12 → 13.63。

[矢量 PDF](../figures/edge/06_ul_p99.pdf) · [绘图 CSV](../figures/edge/06_ul_p99.csv)

### 07　上行时延组成

![上行时延组成](../figures/edge/07_stages.png)

四个面板依次是就绪后等待授权、剩余 K2 等待、接收及后续服务、可直接观测重传等待。这里列第一项。 A 7.11 → 8.30，B 0.47 → 2.00，C 7.04 → 7.94，D 0.82 → 1.81。

[矢量 PDF](../figures/edge/07_stages.pdf) · [绘图 CSV](../figures/edge/07_stages.csv)

### 08　截止前完成比例 CDF

![截止前完成比例 CDF](../figures/edge/08_fraction_cdf.png)

横轴是截止前收到的有效字节百分比，右端跳跃表示已完整交付。低端质量对应零字节或只收到一部分。 A 22.60 → 12.54，B 99.98 → 94.03，C 31.14 → 23.96，D 99.74 → 96.92。

[矢量 PDF](../figures/edge/08_fraction_cdf.pdf) · [绘图 CSV](../figures/edge/08_fraction_cdf.csv)

### 09　用户按时率 CDF

![用户按时率 CDF](../figures/edge/09_ue_cdf.png)

横轴为各 UE 的按时百分比。曲线左端用于观察最弱用户，1 UE 时每个种子只有一个观测点。 A 19.54 → 0.75，B 99.96 → 69.31，C 30.51 → 9.68，D 99.19 → 89.51。

[矢量 PDF](../figures/edge/09_ue_cdf.pdf) · [绘图 CSV](../figures/edge/09_ue_cdf.csv)

### 10　最终完成率

![最终完成率](../figures/edge/10_completion.png)

所有曲线重合时说明最终收齐的比例相同，不能据此推断时限达标。 A 100.00 → 100.00，B 100.00 → 100.00，C 100.00 → 100.00，D 100.00 → 100.00。

[矢量 PDF](../figures/edge/10_completion.pdf) · [绘图 CSV](../figures/edge/10_completion.csv)

### 11　按时完整交付率

![按时完整交付率](../figures/edge/11_on_time.png)

该图按最后一个有效字节判定。分段中任一必需部分迟到都会导致整集合错过预算。 A 19.54 → 10.32，B 99.96 → 90.95，C 30.51 → 23.31，D 99.19 → 95.58。

[矢量 PDF](../figures/edge/11_on_time.pdf) · [绘图 CSV](../figures/edge/11_on_time.csv)

### 12　错过期限比例

![错过期限比例](../figures/edge/12_miss.png)

与图 11 互补，按 10 ms 区分按时和超时。 A 80.46 → 89.68，B 0.04 → 9.05，C 69.49 → 76.69，D 0.81 → 4.42。

[矢量 PDF](../figures/edge/12_miss.pdf) · [绘图 CSV](../figures/edge/12_miss.csv)

### 13　UE 级按时率 P5

![UE 级按时率 P5](../figures/edge/13_ue_p5.png)

先在单轮用户分布内取低分位，检查总体均值是否掩盖部分用户的退化。 A 19.54 → 0.75，B 99.96 → 69.31，C 30.51 → 9.68，D 99.19 → 89.51。

[矢量 PDF](../figures/edge/13_ue_p5.pdf) · [绘图 CSV](../figures/edge/13_ue_p5.csv)

### 14　上行可调度面积占用率

![上行可调度面积占用率](../figures/edge/14_util.png)

特殊槽的授权会按较少符号计费。重复、失败和空授权消耗的面积全部进入分子。 A 1.01 → 11.32，B 3.23 → 31.15，C 0.69 → 8.17，D 2.91 → 28.63。

[矢量 PDF](../figures/edge/14_util.pdf) · [绘图 CSV](../figures/edge/14_util.csv)

### 15　空授权比例

![空授权比例](../figures/edge/15_empty.png)

只数解码成功却无 MAC 用户 SDU 的授权，反映授权和实际缓存的错位。 A 0.48 → 11.83，B 61.80 → 58.24，C 0.00 → 6.02，D 60.20 → 59.20。

[矢量 PDF](../figures/edge/15_empty.pdf) · [绘图 CSV](../figures/edge/15_empty.csv)

### 16　主动空授权比例

![主动空授权比例](../figures/edge/16_pro_empty.png)

只在主动新传中计算。A、C 没有主动请求，缺失值为 N/A。 A N/A → N/A，B 70.02 → 68.83，C N/A → N/A，D 70.76 → 71.80。

[矢量 PDF](../figures/edge/16_pro_empty.pdf) · [绘图 CSV](../figures/edge/16_pro_empty.csv)

### 17　空授权资源份额

![空授权资源份额](../figures/edge/17_empty_share.png)

与图 15 的偏离来自每次空授权的 PRB 和符号数不同。 A 0.54 → 8.92，B 68.84 → 65.07，C 0.01 → 3.64，D 68.71 → 66.60。

[矢量 PDF](../figures/edge/17_empty_share.pdf) · [绘图 CSV](../figures/edge/17_empty_share.csv)

### 18　有效传输效率

![有效传输效率](../figures/edge/18_efficiency.png)

固定业务规模下，增加无业务传输或过量授权会降低单位面积有效比特。 A 47.04 → 41.21，B 14.18 → 14.96，C 69.60 → 57.18，D 15.80 → 16.29。

[矢量 PDF](../figures/edge/18_efficiency.pdf) · [绘图 CSV](../figures/edge/18_efficiency.csv)

### 19　单位按时集合开销

![单位按时集合开销](../figures/edge/19_cost.png)

纵轴为对数。接近零的按时率会放大成本，分母为零的重复不参与均值。 A 4321.41 → 2903.71，B 869.33 → 904.37，C 792.07 → 927.26，D 791.23 → 790.00。

[矢量 PDF](../figures/edge/19_cost.pdf) · [绘图 CSV](../figures/edge/19_cost.csv)

### 20　资源占用与平均时延

![资源占用与平均时延](../figures/edge/20_ul_mean_tradeoff.png)

向左下更佳。路径按 UE 数连接，避免把跨负载的曲线当成同一配置调参。 A 15.54 → 16.92，B 2.81 → 5.43，C 10.85 → 12.09，D 3.32 → 5.13。

[矢量 PDF](../figures/edge/20_ul_mean_tradeoff.pdf) · [绘图 CSV](../figures/edge/20_ul_mean_tradeoff.csv)

### 21　资源占用与 P99

![资源占用与 P99](../figures/edge/21_ul_p99_tradeoff.png)

向左下更佳。额外授权可能缩短等待，无法消除长尾中的所有失败和排队。 A 24.14 → 26.53，B 5.85 → 15.64，C 17.20 → 22.98，D 10.12 → 13.63。

[矢量 PDF](../figures/edge/21_ul_p99_tradeoff.pdf) · [绘图 CSV](../figures/edge/21_ul_p99_tradeoff.csv)

### 22　资源占用与按时率

![资源占用与按时率](../figures/edge/22_on_time_tradeoff.png)

向左上更佳。接近可靠性上限时，主要差异可能反映在横向资源代价。 A 19.54 → 10.32，B 99.96 → 90.95，C 30.51 → 23.31，D 99.19 → 95.58。

[矢量 PDF](../figures/edge/22_on_time_tradeoff.pdf) · [绘图 CSV](../figures/edge/22_on_time_tradeoff.csv)

### 23　平均候选数

![平均候选数](../figures/edge/23_candidates.png)

只统计有效候选非空的分配调用。主动探测会改变候选密度。 A 1.00 → 3.06，B 1.00 → 2.96，C 1.00 → 2.24，D 1.00 → 2.98。

[矢量 PDF](../figures/edge/23_candidates.pdf) · [绘图 CSV](../figures/edge/23_candidates.csv)

### 24　竞争发生比例

![竞争发生比例](../figures/edge/24_competition.png)

候选多于当次可发 DCI 数或需求超过 106 RB 均会计入。详细表另给仅 RB 受限的比例。 A 0.00 → 38.28，B 0.00 → 8.43，C 0.00 → 15.90，D 0.00 → 9.76。

[矢量 PDF](../figures/edge/24_competition.pdf) · [绘图 CSV](../figures/edge/24_competition.csv)

### 25　单次 PUSCH 完成比例

![单次 PUSCH 完成比例](../figures/edge/25_one.png)

一次传完的比例高时，后续分段调度能改变的样本会变少。 A 0.00 → 1.17，B 54.04 → 39.13，C 74.15 → 71.50，D 68.27 → 68.59。

[矢量 PDF](../figures/edge/25_one.pdf) · [绘图 CSV](../figures/edge/25_one.csv)

### 26　平均每集合 PUSCH 尝试次数

![平均每集合 PUSCH 尝试次数](../figures/edge/26_attempts.png)

计入可归属的 HARQ 尝试。多个集合共享同一授权时，各自计一次。 A 2.21 → 2.28，B 1.52 → 1.76，C 1.29 → 1.35，D 1.41 → 1.39。

[矢量 PDF](../figures/edge/26_attempts.pdf) · [绘图 CSV](../figures/edge/26_attempts.csv)

## 周期自主上报

相邻上报约隔 10.31 ms。多用户的连续请求使 DCI 和可用 TDA 同时受到约束。
完整六档数值见[配对表](periodic.md)。

### 01　端到端时延 CDF

![端到端时延 CDF](../figures/periodic/01_end_cdf.png)

读横轴时延和纵轴已完成事务的累计比例。右尾受请求与返回两段共同影响，未收到的事务另计。 A 17.19 → 19.43，B 9.89 → 17.86，C 14.80 → 15.63，D 10.27 → 13.31。

[矢量 PDF](../figures/periodic/01_end_cdf.pdf) · [绘图 CSV](../figures/periodic/01_end_cdf.csv)

### 02　上行完成时延 CDF

![上行完成时延 CDF](../figures/periodic/02_ul_cdf.png)

曲线在 10 ms 虚线处的高度反映按时完成情况。已完成但超时的集合仍保留在右尾。 A 16.99 → 19.16，B 9.71 → 17.08，C 14.63 → 15.40，D 10.10 → 12.99。

[矢量 PDF](../figures/periodic/02_ul_cdf.pdf) · [绘图 CSV](../figures/periodic/02_ul_cdf.csv)

### 03　平均上行时延

![平均上行时延](../figures/periodic/03_ul_mean.png)

结合图 7 判断减少的是等待首个 Grant 还是首次发射后的耗时。 A 11.17 → 10.03，B 3.56 → 6.42，C 10.40 → 9.60，D 3.68 → 4.73。

[矢量 PDF](../figures/periodic/03_ul_mean.pdf) · [绘图 CSV](../figures/periodic/03_ul_mean.csv)

### 04　中位上行时延

![中位上行时延](../figures/periodic/04_ul_p50.png)

典型样本受请求与 TDD 周期的相对相位影响。 A 11.08 → 9.35，B 2.88 → 4.70，C 10.30 → 10.22，D 2.93 → 3.53。

[矢量 PDF](../figures/periodic/04_ul_p50.pdf) · [绘图 CSV](../figures/periodic/04_ul_p50.csv)

### 05　P95 上行时延

![P95 上行时延](../figures/periodic/05_ul_p95.png)

较慢的 5% 包括需要后续授权、空窗和重传的样本。 A 16.99 → 19.16，B 9.71 → 17.08，C 14.63 → 15.40，D 10.10 → 12.99。

[矢量 PDF](../figures/periodic/05_ul_p95.pdf) · [绘图 CSV](../figures/periodic/05_ul_p95.csv)

### 06　P99 上行时延

![P99 上行时延](../figures/periodic/06_ul_p99.png)

分段、重传和主机迟调度都可能进入尾部，比较时同时看配对区间。 A 18.31 → 25.50，B 15.73 → 25.69，C 15.36 → 19.18，D 14.26 → 18.95。

[矢量 PDF](../figures/periodic/06_ul_p99.pdf) · [绘图 CSV](../figures/periodic/06_ul_p99.csv)

### 07　上行时延组成

![上行时延组成](../figures/periodic/07_stages.png)

四个面板依次是就绪后等待授权、剩余 K2 等待、接收及后续服务、可直接观测重传等待。这里列第一项。 A 6.40 → 4.90，B 1.23 → 2.87，C 6.30 → 5.82，D 1.44 → 1.92。

[矢量 PDF](../figures/periodic/07_stages.pdf) · [绘图 CSV](../figures/periodic/07_stages.csv)

### 08　截止前完成比例 CDF

![截止前完成比例 CDF](../figures/periodic/08_fraction_cdf.png)

横轴是截止前收到的有效字节百分比，右端跳跃表示已完整交付。低端质量对应零字节或只收到一部分。 A 44.35 → 60.59，B 95.75 → 82.92，C 45.50 → 49.59，D 95.70 → 89.81。

[矢量 PDF](../figures/periodic/08_fraction_cdf.pdf) · [绘图 CSV](../figures/periodic/08_fraction_cdf.csv)

### 09　用户按时率 CDF

![用户按时率 CDF](../figures/periodic/09_ue_cdf.png)

横轴为各 UE 的按时百分比。曲线左端用于观察最弱用户，1 UE 时每个种子只有一个观测点。 A 42.22 → 52.70，B 95.44 → 72.14，C 44.28 → 42.73，D 95.45 → 80.61。

[矢量 PDF](../figures/periodic/09_ue_cdf.pdf) · [绘图 CSV](../figures/periodic/09_ue_cdf.csv)

### 10　最终完成率

![最终完成率](../figures/periodic/10_completion.png)

所有曲线重合时说明最终收齐的比例相同，不能据此推断时限达标。 A 100.00 → 100.00，B 100.00 → 100.00，C 100.00 → 100.00，D 100.00 → 100.00。

[矢量 PDF](../figures/periodic/10_completion.pdf) · [绘图 CSV](../figures/periodic/10_completion.csv)

### 11　按时完整交付率

![按时完整交付率](../figures/periodic/11_on_time.png)

该图按最后一个有效字节判定。分段中任一必需部分迟到都会导致整集合错过预算。 A 42.22 → 57.12，B 95.44 → 80.64，C 44.28 → 47.67，D 95.45 → 89.01。

[矢量 PDF](../figures/periodic/11_on_time.pdf) · [绘图 CSV](../figures/periodic/11_on_time.csv)

### 12　错过期限比例

![错过期限比例](../figures/periodic/12_miss.png)

与图 11 互补，按 10 ms 区分按时和超时。 A 57.78 → 42.88，B 4.56 → 19.36，C 55.72 → 52.33，D 4.55 → 10.99。

[矢量 PDF](../figures/periodic/12_miss.pdf) · [绘图 CSV](../figures/periodic/12_miss.csv)

### 13　UE 级按时率 P5

![UE 级按时率 P5](../figures/periodic/13_ue_p5.png)

先在单轮用户分布内取低分位，检查总体均值是否掩盖部分用户的退化。 A 42.22 → 52.70，B 95.44 → 72.14，C 44.28 → 42.73，D 95.45 → 80.61。

[矢量 PDF](../figures/periodic/13_ue_p5.pdf) · [绘图 CSV](../figures/periodic/13_ue_p5.csv)

### 14　上行可调度面积占用率

![上行可调度面积占用率](../figures/periodic/14_util.png)

特殊槽的授权会按较少符号计费。重复、失败和空授权消耗的面积全部进入分子。 A 0.67 → 15.48，B 8.11 → 38.92，C 0.74 → 13.76，D 6.41 → 36.90。

[矢量 PDF](../figures/periodic/14_util.pdf) · [绘图 CSV](../figures/periodic/14_util.csv)

### 15　空授权比例

![空授权比例](../figures/periodic/15_empty.png)

只数解码成功却无 MAC 用户 SDU 的授权，反映授权和实际缓存的错位。 A 0.00 → 8.59，B 67.91 → 45.11，C 0.14 → 18.71，D 61.57 → 41.21。

[矢量 PDF](../figures/periodic/15_empty.pdf) · [绘图 CSV](../figures/periodic/15_empty.csv)

### 16　主动空授权比例

![主动空授权比例](../figures/periodic/16_pro_empty.png)

只在主动新传中计算。A、C 没有主动请求，缺失值为 N/A。 A N/A → N/A，B 68.34 → 53.93，C N/A → N/A，D 63.64 → 45.60。

[矢量 PDF](../figures/periodic/16_pro_empty.pdf) · [绘图 CSV](../figures/periodic/16_pro_empty.csv)

### 17　空授权资源份额

![空授权资源份额](../figures/periodic/17_empty_share.png)

与图 15 的偏离来自每次空授权的 PRB 和符号数不同。 A 0.00 → 6.78，B 69.31 → 50.83，C 0.60 → 23.44，D 63.86 → 43.97。

[矢量 PDF](../figures/periodic/17_empty_share.pdf) · [绘图 CSV](../figures/periodic/17_empty_share.csv)

### 18　有效传输效率

![有效传输效率](../figures/periodic/18_efficiency.png)

固定业务规模下，增加无业务传输或过量授权会降低单位面积有效比特。 A 63.62 → 25.91，B 4.84 → 10.20，C 66.67 → 28.92，D 6.16 → 10.77。

[矢量 PDF](../figures/periodic/18_efficiency.pdf) · [绘图 CSV](../figures/periodic/18_efficiency.csv)

### 19　单位按时集合开销

![单位按时集合开销](../figures/periodic/19_cost.png)

纵轴为对数。接近零的按时率会放大成本，分母为零的重复不参与均值。 A 101.35 → 163.37，B 523.39 → 292.04，C 108.32 → 174.37，D 412.62 → 250.42。

[矢量 PDF](../figures/periodic/19_cost.pdf) · [绘图 CSV](../figures/periodic/19_cost.csv)

### 20　资源占用与平均时延

![资源占用与平均时延](../figures/periodic/20_ul_mean_tradeoff.png)

向左下更佳。路径按 UE 数连接，避免把跨负载的曲线当成同一配置调参。 A 11.17 → 10.03，B 3.56 → 6.42，C 10.40 → 9.60，D 3.68 → 4.73。

[矢量 PDF](../figures/periodic/20_ul_mean_tradeoff.pdf) · [绘图 CSV](../figures/periodic/20_ul_mean_tradeoff.csv)

### 21　资源占用与 P99

![资源占用与 P99](../figures/periodic/21_ul_p99_tradeoff.png)

向左下更佳。额外授权可能缩短等待，无法消除长尾中的所有失败和排队。 A 18.31 → 25.50，B 15.73 → 25.69，C 15.36 → 19.18，D 14.26 → 18.95。

[矢量 PDF](../figures/periodic/21_ul_p99_tradeoff.pdf) · [绘图 CSV](../figures/periodic/21_ul_p99_tradeoff.csv)

### 22　资源占用与按时率

![资源占用与按时率](../figures/periodic/22_on_time_tradeoff.png)

向左上更佳。接近可靠性上限时，主要差异可能反映在横向资源代价。 A 42.22 → 57.12，B 95.44 → 80.64，C 44.28 → 47.67，D 95.45 → 89.01。

[矢量 PDF](../figures/periodic/22_on_time_tradeoff.pdf) · [绘图 CSV](../figures/periodic/22_on_time_tradeoff.csv)

### 23　平均候选数

![平均候选数](../figures/periodic/23_candidates.png)

只统计有效候选非空的分配调用。主动探测会改变候选密度。 A 1.00 → 4.44，B 1.00 → 5.42，C 1.00 → 3.74，D 1.00 → 6.13。

[矢量 PDF](../figures/periodic/23_candidates.pdf) · [绘图 CSV](../figures/periodic/23_candidates.csv)

### 24　竞争发生比例

![竞争发生比例](../figures/periodic/24_competition.png)

候选多于当次可发 DCI 数或需求超过 106 RB 均会计入。详细表另给仅 RB 受限的比例。 A 0.00 → 46.62，B 0.00 → 66.86，C 0.00 → 38.48，D 0.00 → 70.99。

[矢量 PDF](../figures/periodic/24_competition.pdf) · [绘图 CSV](../figures/periodic/24_competition.csv)

### 25　单次 PUSCH 完成比例

![单次 PUSCH 完成比例](../figures/periodic/25_one.png)

一次传完的比例高时，后续分段调度能改变的样本会变少。 A 58.62 → 53.13，B 92.64 → 76.10，C 63.08 → 72.18，D 93.37 → 87.18。

[矢量 PDF](../figures/periodic/25_one.pdf) · [绘图 CSV](../figures/periodic/25_one.csv)

### 26　平均每集合 PUSCH 尝试次数

![平均每集合 PUSCH 尝试次数](../figures/periodic/26_attempts.png)

计入可归属的 HARQ 尝试。多个集合共享同一授权时，各自计一次。 A 1.47 → 1.53，B 1.08 → 1.27，C 1.42 → 1.33，D 1.07 → 1.16。

[矢量 PDF](../figures/periodic/26_attempts.pdf) · [绘图 CSV](../figures/periodic/26_attempts.csv)
