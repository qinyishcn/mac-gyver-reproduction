# MAC-Gyver 第二批实验 · 运行与核验

**[打开新报告 RESULTS.md](RESULTS.md)** · [主动上行](reports/proactive_ul_report.md) · [频选上行](reports/frequency_selective_ul_report.md) · [论文对照](reports/Paper_vs_Reproduction.md) · [上一批结果](../README.md)

本批于 2026 年 12 月 17 日至 18 日在 WSL2 Ubuntu 和 Docker 内执行，全部是软件仿真。主仓库、二级子模块和 Docker 环境沿用[上一批部署](../GUIDE.zh-CN.md)。本批只改独立副本，保留上一批源码、配置、图表与数据。论文来源为 [arXiv 2607.26012](https://arxiv.org/pdf/2607.26012)，源码固定到 [wineslab/MAC-Gyver f8fb5e3](https://github.com/wineslab/MAC-Gyver/tree/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85)。本机原论文 PDF SHA-256 为 a504178653c544e74420bdccfe469b206febee625248e144204db60bd6004a8a。

## 1. 从公开数据重画图

本目录是公开交付的根。使用 Python 3.14 与上一级固定的绘图依赖。生成图和报告前可在新克隆中校验内容。

~~~bash
cd batch-v2
sha256sum -c --quiet SHA256SUMS
python3 -m venv /tmp/mg-v2-plots
/tmp/mg-v2-plots/bin/pip install -r ../requirements.txt
/tmp/mg-v2-plots/bin/python scripts/plot_results.py
/tmp/mg-v2-plots/bin/python scripts/overview.py
~~~

图表保存在 [主动调度图](figures/proactive_ul/) 和 [频选图](figures/frequency_selective_ul/)。每张图都提供 PDF 与 PNG。[proactive.csv](processed_data/proactive.csv) 包含每次测量的 P50、P95、P99、交付率、授权次数和资源开销。[frequency.csv](processed_data/frequency.csv) 包含每轮吞吐量、公平性、SRS、调度及晚点率。按种子计算的均值、样本标准差和双侧 95% Student t 区间分别在 [主动统计](processed_data/proactive_ci.csv)、[频选统计](processed_data/frequency_ci.csv) 和 [逐词数统计](processed_data/sizes_ci.csv)。单种子时区间及标准差留空，不能拿单包数代替独立重复次数。

## 2. 本机复跑

需要已编译的第一批 Linux 工作区，镜像 mg-local:ran，OAI 核心网、Compose v2、SCTP 和 TUN。此环境下可用 20 个逻辑 CPU、约 15.5 GiB 内存。gNB 分配 6–9，UE 在 10–19 轮转。使用 0–5 运行共享推理服务。运行前检查没有另一个 mgexp 占用同名容器或地址。容器具有网络与实时调度权限，限隔离测试机。禁止把源码基目录当成新结果目录。

~~~bash
# 仅新建工作区时执行，从 batch-v2 公开目录开始
export LAB="$HOME/AIscheduling"
export RESULT_ROOT="$LAB/batch-v2-new"
bash scripts/setup.sh

# 已部署机器直接进入实际结果根目录
cd "$RESULT_ROOT"
bash scripts/run_all_proactive.sh
bash scripts/run_all_frequency_selective.sh

# 指定种子下标和 UE 数，或只跑一类移动性
REPS="0 1" UES="1 3" bash scripts/run_all_proactive.sh
REPS=0 PROFILES="v0 v1 v2 v5" bash scripts/run_all_frequency_selective.sh
~~~

默认五个种子下标为 0 至 4。各脚本使用独占锁，同一时刻只有一套网络运行。每个种子与 UE 数或移动性配置启动一套网络，组内业务串行。完成后移除本项目容器，确认标签下无遗留。启动失败、未学习完成或断链均保留日志。CAPTURED 表示完成采集。统计脚本复核后才生成 PASS。批处理脚本跳过 PASS，检查失败时保留带时间戳的 failed- 目录，每组最多尝试三次。首种子在现场调试后逐项核验，后续种子通过 run_checked.sh 自动核验。对已验证的数据不做覆盖。需中断时在前台按 Ctrl+C，脚本用 finally 清理本轮网络。创建 pause-pro 或 pause-freq 文件可在当前网络运行结束后停下对应脚本，续跑前移走暂停标记。

~~~bash
# 仅在有完整原始数据的工作区执行
"$LAB/plots/bin/python" scripts/process_results.py --rebuild
"$LAB/plots/bin/python" scripts/srs_checks.py
"$LAB/plots/bin/python" scripts/plot_results.py
"$LAB/plots/bin/python" scripts/overview.py
~~~

[验收清单](processed_data/acceptance.csv) 的 command 列给出每次网络运行的实际入口，同一网络对应多行。原始数据位于 RESULT_ROOT/raw_data/运行名。p-10-0 表示 10 UE、种子下标 0，f-mix16-0 表示 16 个移动 UE 和 16 个准静态 UE。v0、v1、v2、v5 分别对应准静态、1、2、5 km/h。mix8、mix16、mix24 是 5 km/h UE 的数目，paper96 和 paper110 是图 20 的两种路损，levy 表示间歇移动。每轮的 [runs](runs/) 目录提供独立 YAML、信道种子、发流与测量窗、路由和筛选后的日志。完整数据包含终端身份与控制面细节，仅在运行机保留。原始文件哈希可用于比对本地副本。原始证据在本机，公开 GitHub 提供经过筛选的记录与逐包、逐 UE 分析表。复算全部原始数据需要在原工作区执行，公开表足以独立重画图表、重建文档和核对汇总。

## 3. 调度改动与公平性

- 基线使用 OAI 默认 PF，保留正常的 SR、缓存、空闲探测和重传路径，关闭主动候选。运行时标记允许在同一个 gNB 中切换已注册的策略，不能只看初始 YAML。每次切换在 MAC 帧边界读取控制记录，C 行保存生效时刻、信道时钟、序号、学习器、TW、N、分配器名称。切换主动配置会清空旧预测状态。频选只切换 PRB 策略，MCS 保持 default。
- [AUGUSTE 原始实现](https://github.com/wineslab/MAC-Gyver/blob/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85/openair2/LAYER2/NR_MAC_gNB/gNB_scheduler_auguste.c) 用 UE 指针和 RNTI 寻址单独的历史、EWMA、回归系数及状态。预测器 0、1、2 分别用于请求响应、周期上报、输入规模相关推理。EWMA 系数 0.7，20 个样本。线性回归跳过前 10 个事件，收集 60 个有效样本，超过 200 B 才更新，连续同尺寸样本跳过。与论文相同，关闭置信态的错误回退。
- 主动调度三类业务均使用 40 MHz、106 PRB、30 kHz、CDL-C 30 ns、80 dB、0 Hz。5 PRB 冒烟试跑中，300 B 响应被拆小，300 个响应虽收到，学习仍未就绪。新主动组统一改成 10 PRB 最小授权，包括 PF。默认频选保持 5 PRB。
- 实测发现接收回报与候选时标偶尔反向跨 1 至 12 个槽，模 20,480 运算会产生接近整周期的间隔。[时隙检查](scripts/idle_guard.py) 排除超过半周期的反向年龄，只用于学习期空闲判定。单 UE 修正前推理回归反复复位，修正后核验训练日志。此方法假定学习期间没有超过半个 SFN 周期的真实静默。
- 10 UE 同时冷启动时出现 SR 连续 64 次未获服务、重新随机接入和 RLC 失联。仅在本次副本使用[分组预热](scripts/warmup_guard.py)，超过 3 个 UE 时将学习期额外候选按状态表下标拆为 ⌈UE 数 ÷ 3⌉ 个组，按 TDD 周期和槽号轮转。正常 SR 保留。进入置信态后不分组。学习未就绪可再发一次完整训练与测量序列，第一次保留但不合并。测量时所有 UE 必须有真实收包、上行新传、稳定置信态和主动标记，PF 主动标记必须为零。烟测与 1 UE、3 UE 均不限制额外候选。
- [频选策略](https://github.com/wineslab/MAC-Gyver/blob/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85/openair2/LAYER2/NR_MAC_gNB/gNB_scheduler_ulsch_freqsel_policies.c) 是 freqsel_dp 和 freqsel_refined。保留未能放置时的 PF 回退。CDL-B 300 ns、双层、周期 SRS 每 160 槽，固定 32 UE。每 UE 每秒发 234 个 1,000 B UDP 包，聚合目标 59.904 Mbit/s，无额外下行业务。4 s 预热后轮换三种策略，顺序由种子下标对 3 取模循环平移，再按相反次序运行。每段 4 s 中前 1 s 为切换余量，后 3 s 统计。常规组每策略 6 s，Lévy-walk 重复三遍、每策略 18 s。不同策略继承同一条连续的信道和队列历史。它们观察的瞬时信道不同，受控条件不等于逐包配对。
- 每次 CDL 的基础种子为 0xCD100001 加种子下标乘 1009，再加 UE 编号。推理词序列使用 (46000 + 下标) × 101 + UE 编号。BLER 随机状态与移动时段沿用源码按 UE 初始化的常量。Lévy-walk 的种子为 0xA5C3D700 异或 2654435761 × (UE 编号 + 1)，取低 32 位。模拟器按 0.5 Hz 与 16.2 Hz 变换信道时间，未额外生成几何坐标。
- 收包时间按真实应用记录计算，所有时间戳共享宿主系统时钟。频选速率按窗口中真实收到的字节数计算，尾部排队未交付的字节不计入。Jain 指数为 (Σx)² / (32 × Σx²)。PRB-slot 占用为含重传上行累计 PRB 增量除以 106 × 600 × 实际采样秒数，未扣控制和参考信号。每 5 ms 有两个整上行槽和一个混合槽，等权计入。SRS 开销以样本对数和周期表示，调度开销用授权量、频选提交尝试与 ≥500 µs 晚点时隙比例表示。每次检查窗口内的 MAC 计数只取内部采样点并留 12 ms 边界，避免把下一策略的计数混入。没有把分支尝试次数当成成功提交次数。

## 4. 版本与失败记录

原始工作区的 gNB 二进制 SHA-256 运行前后均为 76218094fe841a69302f61bc5eb3d61d2a53c96c3f9920c340cc6951855bb5f1。实验使用的测量代码由 [instrument_batch.py](scripts/instrument_batch.py) 在实验副本中添加。首次频选采集早于两项学习阶段的修复，频选不注册 AUGUSTE，不调用这两项逻辑。单 UE 的正式首轮早于多 UE 分组适配，该分支对 1 至 3 UE 直接放行。各轮具体策略以 mac.log 的 C 行和 windows.json 为准。

失败台账把未通过的网络尝试与正式样本分开。SRS 冲突出现在入网阶段，保留原始断言，未通过关闭检测或缩减人数绕过。第四轮即 rep=3 的 1 UE (1,2) 和 3 UE (0,1) 请求响应均在首次预热后就绪偏晚，对应 windows.json 指向追加序列，未把首次序列混入正式统计。日志中 rep 从 0 开始。

## 5. 数据字段

events 文件的 G 行依次为墙钟、RNTI、帧、槽、起始 RB、宽度、MCS、主动标记、gNB 信道秒数。U 行为主动授权回报的时间、RNTI、CRC、用户字节、RB 数。L 行为学习状态变化，1 表示置信态。A 行记录反向时间差。S 行为时间、RNTI、起始 RB、逐 RB 的 SRS 信道功率。频选 recv.log 记录接收时刻、UE、序号、发送时刻，每包大小固定。推理端日志按 UE、端口和向量摘要关联，公开的 [packets.csv](processed_data/packets.csv) 提供可重算的时延样本。时间字段为毫秒，频域位置从 0 开始。
