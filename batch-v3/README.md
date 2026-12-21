# MAC-Gyver 第三批实验 · 预测式完成感知上行调度

**[阅读中文实测报告](RESULTS.md)** · [统计口径与场景](METHODS.md) · [算法](reports/Algorithm_Design.md) · [标准化影响](reports/Standardization_Impact.md) · [失败记录](reports/Failure_Analysis.md)

这是 OAI 5GC + nr-softmodem + nr-uesoftmodem 在 MAC-EMU 模式下的协议栈实验。无需无线电设备。没有进行 OTA 实测。只想看结果，可以直接点击上面的报告。需要核查数据或重新画图，按第一节操作即可。重新跑整个网络需要 Linux、Docker 和已有的第二批实验环境。

## 1　下载报告、核验并重画图

在 Windows 上打开“Ubuntu”终端，或在 Linux 打开终端。下列各段命令均在 Bash 执行。git clone 会在当前目录建立本地副本。第一次使用时请从一个空目录开始。已下载的读者直接进入 batch-v3。

~~~bash
git clone https://github.com/qinyishcn/mac-gyver-reproduction.git
cd mac-gyver-reproduction/batch-v3
sha256sum --quiet -c SHA256SUMS
python3 -m venv /tmp/mg-analysis-v3
source /tmp/mg-analysis-v3/bin/activate
python -m pip install -r requirements.txt
python scripts/verify.py
python scripts/plot_results.py
~~~

分析环境采用 Python 3.14，依赖固定在 requirements.txt。校验须先于重新画图，因为 PDF 写入日期会改变。脚本只读取本目录内的表。experiments 下每次建网的 sets.csv.gz 为压缩 CSV，Python、7-Zip 或 gzip 都能读取。每一行代表一次正式生成的集合或预热网络的 prime 流量，汇总时排除 prime。processed_data/windows.csv 每行对应一个正式策略窗口，confidence.csv 是各配置均值、样本标准差及 95% 置信区间。paired.csv 和 paired_ci.csv 按同一信道种子做差。mac_evidence.csv 和 audit.csv 分别提供运行样本与调度核查。figures 内有对应 PNG 和 PDF。数据文件的相对路径在 Linux 和 GitHub 一致。

## 2　建立独立实验副本

完整运行使用 WSL2 Ubuntu，20 个逻辑 CPU，约 15.5 GiB 可见内存。实测镜像和编译工具版本见 [环境记录](provenance/environment.txt)。需要 Docker 访问权限、Compose v2、Git、Python 3、GCC、patch、支持 TUN 的内核和空闲的实验网络。复用本机已有 mg-local:ran 镜像、MySQL、OAI AMF/SMF/UPF 及 batch-v2 模型，ONNX Runtime 1.32.0、tokenizers 1.0.0、NumPy 2.5.5 运行在 Python 3.12 容器中。新机器请先按[第一批部署说明](../GUIDE.zh-CN.md)和[第二批说明](../batch-v2/README.md)建立可用的第二批环境，保留其构建树、mg-lab、tools 及 model。单独克隆报告库不含上游完整编译树、私有控制面配置和模型权重。

~~~bash
docker version
export LAB="$HOME/AIscheduling"
export RESULT_ROOT="$LAB/batch-v3-replay"
bash scripts/setup.sh
cd "$RESULT_ROOT"
bash scripts/compile.sh
bash scripts/smoke.sh
~~~

setup.sh 仅接受一个不存在的新目录。它从 LAB/batch-v2 复制源码和构建产物，应用新模块及集成修改，复用只读模型。compile.sh 调用 Ninja 构建 gNB 和 UE。查看 logs/ninja.log 可定位编译错误。smoke.sh 先运行 C 断言测试，再用 1 台和 5 台 UE 验证真实网络和五种策略。源码位于 MAC-Gyver/openair2/LAYER2/NR_MAC_gNB，概率计算和分配逻辑在 src/prob.h、src/completion.h。修改这两个文件后执行 compile.sh。已有结果不可直接作为新版本的结果，应使用新的 RESULT_ROOT。详见[源码导读](reports/Source_Code_Guide.md)。

## 3　启动一组测量与切换策略

每条命令自动建网、等待所有 UE、配置路由、下发控制、预热、发送、收集并关闭本次网络。不要同时运行第一、二批的 mgexp 网络。每一个自定义实验请给出不同名字，以免被断点续跑跳过。

~~~bash
cd "$RESULT_ROOT"
python3 scripts/single.py demo E --ues 8 --kind xr --bytes 4993 --budget 80 --ms 10 --mode 0 --tw 12
python3 scripts/single.py burst D --ues 5 --kind ai --bytes 10000 --ms 20
python3 scripts/single.py hints E --ues 5 --kind ai --mode 3 --lag 1 --quant 0.5 --update 1 --error 2
analysis/bin/python scripts/process_results.py custom-
gzip -cd experiments/custom-demo/windows.csv.gz | head
~~~

A 是响应式 PF，B 是 AUGUSTE 加 PF，C 是响应式完成感知，D 是 AUGUSTE 加完成感知，E 是联合预测。策略通过 run.py 的 toggle 写入运行时控制，0/3/4 分别对应 PF、完成感知和预测式完成感知。UE 数由 --ues 选择，--budget 为 10 至 106 PRB，--bytes 是字节数，--ms 为毫秒，XR 下只改 VR 的大小与时限，CG 取其 2/3 和 50 ms。--tw 12 代表 TW=1、N=2。--mode 0 至 4 代表 U0 至 U4，5 为当前状态 Oracle。--lag、--quant、--update 是辅助报告延迟、时间量化步长和每隔多少个集合更新，--error 是额外时刻偏差。单个 demo 无整组 prime 和完整配对，不参与正式分析。

## 4　批量运行、停止与续跑

~~~bash
cd "$RESULT_ROOT"
bash scripts/run_all.sh >logs/full.log 2>&1
~~~

另一个终端可用以下命令观察和停止。通常需要数小时。停止标志在网络组之间生效，会等当前组收尾。直接中断进程时 finally 尝试清理，若被强制结束，请先核实 Docker 中 mgexp 确属此次副本，再在该副本运行 MAC-Gyver/mg-lab/run.sh down。

~~~bash
cd "$HOME/AIscheduling/batch-v3-replay"
tail -f logs/full.log
# Ctrl+C 退出日志查看
bash scripts/stop.sh
# 需要继续时，先检查当前建网组已结束
test ! -f .pause || mv .pause logs/pause.previous
bash scripts/run_all.sh >>logs/full.log 2>&1
~~~

完成容量标定后可按子任务单独运行。完整矩阵由 scripts/matrix.py 和 more.py 生成。base 包括旧三项业务全部 A–E，xr、stress、sweep 对应缩放 XR、论文原负载及 PRB 扫描，ai、extra 为推理突发，ablate 为辅助信息、风险、资源估计、权重和 TW/N。末尾数字为重复编号 0 至 4。

~~~bash
python3 scripts/run.py base 3 0
python3 scripts/matrix_runner.py xr stress sweep
python3 scripts/matrix_runner.py ai extra ablate
~~~

失败网络最多尝试三次，保留 failed- 前缀目录。PASS 仅表示网络采集完成，仍需离线解析核查。若日志损坏，将有问题的组完整移到 raw_data 之外的诊断目录，再用相同参数重跑。原版参数可从 configs/plan.json 逐行对照。本机重新测量会按新容量计算负载。精确沿用此报告的固定业务大小时，在建网副本中复制公开的 configs/scale.json，再直接调用 matrix_runner.py。

## 5　从本地原始记录复算

~~~bash
cd "$RESULT_ROOT"
source analysis/bin/activate
python scripts/process_results.py all
python scripts/audit.py
python scripts/progress.py
python scripts/aggregate.py
python scripts/plot_results.py
python scripts/verify.py
~~~

仅完整 115 组的正式计划适用最后的全量校验。原始 gNB、业务、路由日志保留在本地 raw_data。公开目录保留按集合的导出结果、去除控制面信息的事件样本、校验表和源码。收到日志的复核者可从原始文件重算，公开读者可以独立重算逐集合 TSR、各组配对差值并重新绘图。
