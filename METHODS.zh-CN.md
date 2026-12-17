# 实验方法、修改与复核

## 来源与部署

- [论文全文](https://arxiv.org/pdf/2607.26012) 共 17 页，本地 PDF 的 SHA-256 为 `a504178653c544e74420bdccfe469b206febee625248e144204db60bd6004a8a`。主要对照第 III、IV、V 节和图 14、15、20。
- [主仓库固定版本](https://github.com/wineslab/MAC-Gyver/tree/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85) 使用 `mac-gyver` 分支。先阅读 [构建文档](https://github.com/wineslab/MAC-Gyver/blob/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85/doc/BUILD.md) 和 [mac-emu 示例](https://github.com/wineslab/MAC-Gyver/tree/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85/examples_macemu)。两级递归子模块均已检出，主仓库和子模块的 Git 对象连通性检查通过。
- 本机为 i5-13600K、20 个逻辑 CPU、WSL2 Ubuntu 26.04。宿主 GCC 15.2、CMake 4.2.3、Docker 29.1.3，已有 TUN、SCTP 和空闲的 MySQL、OAI 核心网镜像。缺少 Compose、主机侧的专用 ASN.1 编译器、SCTP 和 libconfig 开发环境等。Compose 2.40.3 在项目中解包，应用依赖均在 Docker 内。
- 实验使用 Ubuntu 24.04 容器，复用本机 OAI 构建依赖缓存，核对 ASN.1、SIMDe 版本与本项目 `build_helper` 一致。仅复用依赖，gNB、UE 和调度策略均由本仓库源码编译。初次尝试安装额外包时旧索引出现 ICU、Zstd 404，改用本次目标依赖集，包括 `libyaml-dev`、MGEN、IP 工具和 iperf3。可选的 libcap 开发包未检出，未阻止本次构建。应用镜像另存为本地归档。公开仓库的 Dockerfile 另从 Ubuntu 基础镜像构建成功，已检查 ASN.1、SIMDe、MGEN、动态链接和绑定库。正式仿真使用缓存依赖构建的镜像，未在第二个镜像上重跑全部实验。
- [环境与镜像摘要](provenance/environment.txt) · [提交号与二进制校验值](provenance/source.txt) · [构建日志摘录](provenance/build-excerpt.txt)。固定的是项目、子模块和两项源码依赖，软件包镜像源会更新。不同主机的二进制和实时性能可能不同。

## 调度路径

| 环节 | 代码与本次选择 |
|---|---|
| 构建和注册 | `CMakeLists.txt` 把 AUGUSTE、频选和默认策略编入目标。`openair2/GNB_APP/MACRLC_nr_paramdef.h` 定义 YAML 键。`openair2/LAYER2/NR_MAC_gNB/nr_sched_registries.c` 提供注册表 |
| 时钟、传输和信道 | `openair2/MAC_EMULATOR/` 下 `macemu_gnb.c` 驱动时隙，`macemu_ue.c` 处理 UE，`macemu_transport.c` 承载本地消息。`macemu_channel.c`、`cdl_channel.c` 和 `bler_curves/` 提供信道、反馈和误块模型 |
| 默认基线 | `gNB_scheduler_ulsch_default_policies.c` 的 `proportional_fair`。UL、DL 的 MCS 选择均为 `default`，额外候选策略为 `none` |
| 主动上行 | [gNB_scheduler_auguste.c](https://github.com/wineslab/MAC-Gyver/blob/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85/openair2/LAYER2/NR_MAC_gNB/gNB_scheduler_auguste.c) 同时挂接 `dl_tx_observers`、`ul_grant_result_observers` 和 `ul_candidate_request_policy`。AUGUSTE 预测上行到达并追加候选，资源分配仍为 PF |
| 频选上行 | [gNB_scheduler_ulsch_freqsel_policies.c](https://github.com/wineslab/MAC-Gyver/blob/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85/openair2/LAYER2/NR_MAC_gNB/gNB_scheduler_ulsch_freqsel_policies.c) 将 `freqsel_dp` 映射到论文 Fixed，其依据是固定公平份额宽度、每 UE 一个优选连续区间和加权区间调度。该名称中的 dp 不能直接理解为论文离线全局最优算法。`freqsel_refined` 先确定用户次序，再优化区间起点和宽度。两者均允许回退 |
| 提交与统计 | `gNB_scheduler_ulsch.c` 收集候选、提交 PUSCH、维护 HARQ。`gNB_scheduler.c` 输出新增累计计数。`examples_macemu/mgen.sh` 生成每 UE 绑定源地址的上行流，在对端按时间窗累计字节 |

## 本地改动与失败处理

[测量脚本](scripts/instrument.py) 从固定提交生成以下五处源文件修改。未修改 PF 权重、频选目标函数、HARQ 判决或 BLER 曲线。

1. `gNB_scheduler_auguste.c` 关闭 Confident 状态因连续未命中或空授权而回到 Learning 的保护逻辑，与论文第 IV 节的评测方式对应。本地另测 TW=0、N=1。一次试跑在流量开始前转入 IDLE，未完成学习，已排除。更新脚本后只有看到学习就绪日志才启动正式探测。默认编译点为 RTT EWMA、系数 0.7、20 个学习样本、超过 200 字节的有效事件、TW=1、N=2。
2. `nr_radio_config.c` 原始 SRS 周期按最大 90 UE、10 时隙周期估计，理想值 900，映射到 1280 时隙。这里对偏移小于 160 的配置取 160 时隙。每周期两个完整 UL 时隙，32 个 UE 的 SRS 偏移最大为 159。脚本限制最多 32 个 UE。只改 SRS，不改 SR 周期。
3. `gNB_scheduler.c`、`gNB_scheduler_ulsch.c`、`gNB_scheduler_ulsch_freqsel_policies.c` 增加单 gNB、单 MAC 调度线程使用的累计计数。AUGUSTE 标记可能与本来就需要的授权重叠。频选分支在提交之前计数，可确认执行了区间选择，不能据此断言每次提交均成功。
4. 原版纯忙等首轮出现约 48 ms 停顿，日志记录连续 10 次 PUSCH DTX 后停止调度，正式窗口 UL 为零。保留诊断目录，该轮及同一时钟设置下的 ping 均未合并到正式样本。正式测量设置 `MACEMU_SLOT_SLEEP_MARGIN_US=250`，未修改宿主实时调度限额。gNB 使用 CPU 6–9，时隙线程为 9，BLER 为 6，UE 在 10–19 间轮转。此绑定针对 WSL 虚拟 CPU，不能保证独占物理核。
5. [启动适配](scripts/prepare.sh) 将 Compose 项目命名为 `mgexp`，使用独立桥接网络和临时数据库，增加 memlock 限额。32 UE 采用 350 ms 启动间隔并等待全部隧道。一次 Refined 启动时更新脚本导致发流前退出，改用固定副本重跑。早期容器退出阶段曾产生 core，后续 gNB 改用 SIGINT 退出并限制容器 core 文件。控制面日志、瞬时错误和原始诊断保留在本地，公开数据不含核心网用户库。

## 指标定义

- **RTT** 由外部数据网容器发送 300 字节 ICMP 负载，UE 通过隧道回包。前 50 次预热单独留存。以 Linux ping 打印的每包毫秒数计算线性插值分位数，平均值取 ping 的高精度汇总。使用 `-D` 记录时间，并检查路由、策略挂接和 `learner ready` 在统计前出现。
- **UDP 接收吞吐** 为窗口内 MGEN 的 `RECV` 记录中 `size` 之和乘 8，除以窗口秒数和 10⁶。用每个 UE 的原始日志重算，再与上游汇总对照。20 秒窗口按接收时间截取，不按发送序号截取。两端共享同一个系统时钟，`RECV - sent` 是已到达包的应用层单向时延，含缓存、协议栈和主机调度。过载时有排队、窗口截尾和可能丢包，不能把它解释成空口时延或稳态均值。
- **上行 PRB-slot 占用率** 为 gNB 上行累计 `used_prb_aggregate` 的窗口差值，除以 `106 × 600 × 实际采样秒数`。每秒 200 个 TDD 周期，每周期有两整一混三个 UL 机会。含重传，整时隙和混合时隙等权。分母未扣控制、参考信号和保留资源。
- **新传 PRB-symbol 占用率** 以 `Σ(rbSize × nrOfSymbols) / (106 × 32 × 200 × 实际采样秒数)` 计算。每周期上行符号数为 14+14+4。该项只统计新传，不能和含重传的 PRB-slot 指标直接相减。两项与图 15 按「UE 是否获调度」计算的时隙比例口径不同。
- **时隙晚点比例** 为相邻窗口采样点之间出现 `freeze: slot … late by … us` 的次数除以 `2000 × 实际采样秒数`。每条表示一个时隙晚点至少 500 µs，多条可能属于一次连续停顿。`worst_late_us` 取这些记录的最大值。晚点不等同于丢包。
- **Jain 公平指数** 按每 UE 的 UL 接收速率计算 `(Σx)² / (n × Σx²)`。完整数字见 [metrics.csv](data/metrics.csv)。同一信道配置默认以 `0xCD100001 + UE ID` 初始化 CDL，独立启动时接入时刻、业务相位、线程抖动与反馈序列并未逐包对齐。

## 可复核边界

本地没有连接 Foxconn RU、Sierra 商用 UE 或真实射频链路。论文主动调度的 OTA 结果、OAL 校准、真实信道下的 BLER、推理应用和周期上报均未在本机实测。频选试验对照图 20 的默认 MCS 组。没有把 Oracle、图 19 离线预期频谱效率或图 21–24 的其他移动场景作为本机结果。每个条件单次测量，缺少独立重复与置信区间。负载切换和跨核调度会造成误差，尤其在大规模场景。
