# MAC-Gyver 上行 Completion-aware Scheduling

[**阅读中文实验报告**](RESULTS.md)　·　[全部 78 张图](docs/GALLERY.md)　·　[配对差值与置信区间](processed_data/effects.csv)　·　[矩阵与种子](processed_data/status.csv)

在 batch-v2 独立副本完成 360 个正式窗口、72 个配置、5 个配对种子。三类业务共 758,913 个实际就绪的上行集合。没有 OTA 测试。10 UE 周期上报中，AUGUSTE 下完成感知相对 PF 提高 8.37 个百分点的按时率。Reactive 下相同改动降低 9.45 个百分点。两条路径的差异详见报告。

![周期上报按时完成率](figures/periodic/11_on_time.png)

|资料|入口|
|---|---|
|设计|[公式映射](docs/FORMULAS.md)、[调用链及信息接口](docs/DESIGN.md)、[变更清单](docs/FILES.md)、[采样与字段](docs/MEASUREMENT.md)|
|业务分表|[请求响应](docs/rr.md)、[推理](docs/edge.md)、[周期上报](docs/periodic.md)|
|正式数据|[每个窗口](processed_data/summary.csv)、[每个配置](processed_data/performance.csv)、[区间](processed_data/metrics_ci.csv)、[分用户](processed_data/per_ue.csv)、[输入词数](processed_data/edge_size.csv)|
|核验|[就绪时间与敏感性](processed_data/audit.csv)、[重传异常](processed_data/retx_qa.csv)、[案例授权](evidence/case_grants.csv)、[运行证据](evidence/)、[自动检查](evidence/verification.txt)|
|代码|[策略与采集](source/)、[部署与运行](scripts/)、[处理与绘图](analysis/)、[测试](tests/)、[配置](config/)|

## 直接重绘公开结果

公开目录含全量逐集合、逐事务的压缩 CSV 以及 78 组绘图数据。Python 使用 NumPy、Matplotlib、Pillow。以下命令在本目录执行。先验校验只用于原始下载副本，重新生成的 PDF 时间戳可能不同。

```bash
sha256sum -c --quiet SHA256SUMS
PYTHON="$HOME/AIscheduling/plots/bin/python" bash analysis/redraw.sh
"$HOME/AIscheduling/plots/bin/python" tests/verify.py
```

重绘时也可以通过 PYTHON 指向其他已装依赖的解释器。仅重新生成图表无需运行 Docker。

## 从 batch-v2 全新复现

要求本机已有可运行的 [batch-v2](../batch-v2/README.md) 完整 WSL 工程、mg-local:ran 镜像、原核心网容器镜像、tools、model 和 plots 环境。上游提交 f8fb5e3e435c42bd4a2938981fdf12a415ff0d85。普通 GitHub 克隆不含 OAI 编译树、模型和容器镜像。不要与其他 mgexp 网络并发。下列命令只用于目标尚不存在的新部署。保留旧结果时另用新的父目录，并将已验证的 batch-v2 以只读来源方式放在目标的同级。

```bash
# 在仓库根目录运行
dest="$HOME/AIscheduling/batch-v2-completion-aware"
test ! -e "$dest" || exit 1
cp -a batch-v2-completion-aware "$dest"
cd "$dest"
bash scripts/setup.sh
bash scripts/start.sh
```

setup 先复制原工程，验证两个 PF 路径，再从原始文件生成源码增量并在原 Docker 工具链中编译。start 编译公式测试，执行路径检查、预实验、正式矩阵、汇总和绘图。主实验每个联网分组包含三种业务、每种四个轮换窗口。整轮实测约 3 小时 7 分钟，机器调度可能改变时长。运行结束自动关闭本组容器。若从公开副本重新跑，重新生成的结果以本地 raw_data 和 processed_data 为准，evidence 仍是本报告的原始快照。

## 已部署服务器上的命令

```bash
cd /home/qinyi/AIscheduling/batch-v2-completion-aware
# 看进度
tail -n 15 logs/formal
find raw_data -name PASS | sort
# 只重算与重画
bash analysis/all.sh
# 断点续跑，已通过的联网组会跳过
bash scripts/start.sh
# 从第二个终端请求在当前联网组排空后停止
bash scripts/stop.sh
```

如需单独测试一个组合，可在无其他 mgexp 运行时执行以下命令。它仍运行三类原始业务，使用独立 smoke 输出，不能并入正式数据。

```bash
python3 scripts/run.py smoke --ue 1 --trigger auguste --scheduler completion_aware
```

trigger 可选 reactive 或 auguste，scheduler 可选 pf 或 completion_aware。单个正式分组选用 `python3 scripts/run.py formal --ue 10 --rep 0`。失败记录按 failed 前缀保留，在联网组粒度自动重试，最多三次。若曾执行 stop.sh，通过 start.sh 清除停止标记并恢复。

## 修改与复核

- [design.json](config/design.json) 内 ul_ms、eta 生成 C 常量，end_ms 为事务判定门限，warm 和 target_per_repeat 控制计量规模。业务载荷、周期和端口在 workloads.py，推理模型在 edge.py。修改周期需同步 design.json 与流量源。无线配置以 common.py 从原场景生成的各组 YAML 为准。
- 修改代码或参数后请使用新的实验副本。已有 PASS 是原条件下的检查点，不能与新参数混用。重编译的实际命令为 `python3 scripts/install.py && bash scripts/compile.sh`，生成二进制后用 `sha256sum MAC-Gyver/cmake_targets/ran_build/build/nr-{ue,}softmodem >provenance/compiled.sha` 记录新实验哈希。只有主动更换设计时才为新副本重新冻结 `sha256sum config/design.json >provenance/frozen.sha`。
- 运行时查看 raw_data/formal-UE-重复号/ 下的 events、gnb.log、windows.json、validation.json 与应用日志。逐槽文件在服务端完整保留，公开目录精选 10 UE 第一个种子的全部授权、候选和预测 CSV，并附所有种子的逐集合记录、三个异常事务、图表和汇总表。
- 本次先以 1 UE 验证 A/B，ICMP 均 155/155，推理均收到 153 条，MGEN 原始接收 292/293 条（PF / 主动 PF，含预热与末尾）。早期控制脚本多带的参数检查已隔离。修复跨帧关联后重跑两个预实验负载和整个正式矩阵。没有混入旧检查结果。编译成功，macemu_ue.c 原有未使用的 poll_ret 警告保留。

