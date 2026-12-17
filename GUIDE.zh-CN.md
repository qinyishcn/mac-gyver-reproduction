# MAC-Gyver 本地操作指南

命令在 Ubuntu 的 Bash 中执行。本次机器使用 Windows + WSL2 Ubuntu，在项目的 `report` 目录执行。新机器可把本报告仓库克隆到任意目录，在仓库根目录执行。建议在 Linux 文件系统中放置并编译源代码，避免跨文件系统写入大量 ASN.1 文件。

## 1. 部署与编译

需要 Git、Bash、Python 3、Docker Engine、Docker Compose v2、SCTP 和 `/dev/net/tun`。本机有 20 个逻辑 CPU，WSL 可用内存约 15.5 GiB。上游启动脚本要求至少四个 Docker CPU。RAN 和 UPF 容器需要特权、TUN 和实时线程能力。只在可信、隔离的开发机上运行。实验网络使用 `10.72.0.0/24`，UE 地址池为 `12.1.1.0/24`，运行前确认网段不冲突。

```bash
export LAB="$HOME/AIscheduling"
docker version
test -c /dev/net/tun
grep SCTP /proc/net/protocols
bash scripts/build.sh
tail -n 5 "$LAB/build-latest.log"
cat "$LAB/linkage.log"
```

`build.sh` 首次拉取完整仓库和递归子模块，锁定版本。已有目录必须匹配固定提交。请使用实验专属目录。脚本会修改五个调度和无线配置文件，生成 `mg-lab`，保留原始 `examples_macemu`。运行中的实验会阻止重新编译。修改过的代码可用 `git -C "$LAB/MAC-Gyver" diff` 检查。

镜像查找顺序为本地 `mg-local:ran`、本机归档 `$LAB/mg-ran.tar.gz`、`scripts/Dockerfile`。本机镜像打包了编译器、ASN.1、SIMDe、YAML、SCTP、MGEN 和绑定源地址的共享库。若 Ubuntu 没有 Compose，脚本尝试下载 `docker-compose-v2` 到 `$LAB/tools` 并在目录内解包。其他发行版请预装 Compose v2。可用 `JOBS=6 bash scripts/build.sh` 降低构建并行度。运行时无需射频设备、GPU 或接入公网移动网络。

## 2. 手动启动、查看和停止

```bash
DL=10 UL=5 WARMUP=4 DURATION=10 bash scripts/start.sh static-pf-1-80
docker exec mg-gnb ip -br addr
docker logs mg-gnb 2>&1 | grep -E 'MGSTAT|policy:|NGSetupResponse' | tail
docker logs mgexp-ue-0 2>&1 | grep -E 'PDU Session Establishment Accept|TUN Interface'
bash scripts/measure.sh static-pf-1-80 ping
bash scripts/measure.sh static-pf-1-80 udp
bash scripts/stop.sh
docker ps -a --filter label=com.docker.compose.project=mgexp
```

等到 `attached: 1/1` 后再发流。`measure.sh` 使用与启动相同的场景名。UDP 发流会创建一个共用的流量容器，每次启动执行一次。下一轮先停止。`stop.sh` 按项目标签移除这批 UE、流量容器、RAN、核心网和临时卷，保留磁盘结果。若启动失败，也可直接调用停止脚本。不要并行启动两套同名实验。

`nr-softmodem` 和 `nr-uesoftmodem` 都由 `--nfapi MACEMU` 启动，没有独立的 `mac-emu` 二进制。`mg-gnb` 和 UE 共用网络命名空间。流量脚本按隧道 IP 建立策略路由，上行用 `libmgen_bind.so` 绑定 UE 源 IP。外部数据网容器 `mg-ext-dn` 经 UPF 访问各 UE。直接在 gNB 容器向外部地址发未绑定源地址的流量可能绕过无线链路。

## 3. 重跑实验

```bash
# 每条命令自行启动和清理
COUNT=300 INTERVAL=0.053 bash scripts/experiment.sh static-pf-1-80 ping
COUNT=300 INTERVAL=0.053 bash scripts/experiment.sh static-auguste-1-80 ping
TW=0 N=1 bash scripts/build.sh
COUNT=300 INTERVAL=0.053 bash scripts/experiment.sh static-auguste-1-80 ping
TW=1 N=2 bash scripts/build.sh
DL=10 UL=5 WARMUP=4 DURATION=10 bash scripts/experiment.sh static-pf-1-80 udp

# 32 UE，两个路损点，每点三种策略。每个场景使用独立的核心网与 gNB
DL=10 UL=60 WARMUP=8 DURATION=20 bash scripts/sweep.sh

# 也可只跑一个场景
bash scripts/experiment.sh mixed-fixed-32-96 udp
# 改成 8 UE、固定路损，只比较两种策略
UES=8 LOSSES=96 POLICIES="pf fixed" bash scripts/sweep.sh
```

| 变量或字段 | 含义 |
|---|---|
| `LAB`、`RESULTS` | 编译工作区与原始结果目录。默认分别为 `$HOME/AIscheduling` 和 `$LAB/results` |
| `<信道>-<策略>-<UE数>-<路损dB>` | 场景名。如 `mixed-refined-32-110`。支持 1 至 32 个 UE |
| `static / mixed / slow / fast` | CDL-C 30 ns、0 Hz；CDL-B 300 ns 混合移动；CDL-B 全 0.5 Hz；CDL-B 全 16.2 Hz |
| `pf / auguste / fixed / refined` | 默认 PF、主动候选、固定宽度频选、可变宽度频选。后两者实际注册名为 `freqsel_dp`、`freqsel_refined` |
| `DL / UL` | 小区总发流目标，单位 Mbit/s。上游按每包 1000 B、每 UE 整数包率向下取整，两个方向均须大于零 |
| `WARMUP / DURATION` | UDP 预热秒数和接收统计秒数。默认 8 和 20 |
| `COUNT / INTERVAL` | 单 UE ICMP 的正式探测包数和期望间隔秒数。默认 300、0.053，另发 50 个预热包。若 AUGUSTE 尚未就绪，脚本最多追加八批 50 个包，超限则标记失败。Linux 实际间隔有抖动 |
| `TW / N` | 主动调度容差和周期末允许的时隙数，属于编译参数。默认 1 和 2。`TW=0 N=1 bash scripts/build.sh` 重新编译再运行，恢复时执行 `TW=1 N=2 bash scripts/build.sh` |
| `PROFILE / UES / LOSSES / POLICIES` | 批量实验的信道类型、UE 数、以空格分隔的路损及策略列表。默认 `mixed`、32、`96 110`、`pf fixed refined` |

`scripts/scenario.py` 每次启动都会生成 `$LAB/MAC-Gyver/mg-lab/scenarios/<场景>/gnb.yaml` 和 `channel.yaml`。长期调整时修改生成器。先改配置再启动，一次比较只改变被研究的参数。改动带宽、上下行时隙或 numerology 后，必须同时调整 `analyze.py` 的资源分母。`MACEMU_SLOT_SLEEP_MARGIN_US` 在 `prepare.sh` 中设为 250，改变它后执行 `bash scripts/prepare.sh`，并让所有比较组采用相同设置。

## 4. 核对结果与重画图

本仓库自带公开的逐包记录和调度日志摘录。只重算本报告时，无需 Docker 或重新发流。

```bash
python3 -m venv "$LAB/plots"
"$LAB/plots/bin/python" -m pip install -r requirements.txt
python3 scripts/analyze.py evidence data
"$LAB/plots/bin/python" scripts/plot.py data figures
```

本次绘图使用 Python 3.14，若其他 Python 版本没有对应的 wheel，可在独立虚拟环境安装兼容版本的 matplotlib 和 numpy。新实验建议使用单独输出目录，避免与报告已有样本混合。

```bash
python3 scripts/collect.py "$LAB/results" "$LAB/export"
python3 scripts/analyze.py "$LAB/export" "$LAB/metrics"
"$LAB/plots/bin/python" scripts/plot.py "$LAB/metrics" "$LAB/figures"
cat "$LAB/metrics/metrics.csv"
```

- `status.txt` 为上游吞吐检查或 ICMP 脚本状态，仍要检查在线 UE 数、失败日志和时隙超时。
- `window.txt` 为 Unix 时间窗口。`ul.tgz`、`dl.tgz` 含原始 MGEN 接收日志和控制文件。`analyze.py` 按接收时刻重算每 UE 字节量并与 `per_ue.csv` 对照。收包窗口与发包窗口不同，边界排队可使接收值略高于目标。
- `gnb.log`、`upf.log`、`ue0.log`、`interfaces.txt`、`instrument.patch` 留在本机。公开材料仅收录实验配置、应用层数据、筛选后的 `scheduler.log` 和版本信息。不要公开整份核心网日志或内存转储。
- `MGSTAT` 从左到右为 Unix 时间、新传授权数、带 dApp 请求标志的新传数、新传 PRB×符号数、Fixed 和 Refined 频选提交尝试数、有 SRS 矩阵的新传数、含重传的上行和下行累计 PRB 数。约每 100 ms 采样一次，取最接近窗口两端的差值。`fixed_attempts` 和 `refined_attempts` 在提交前统计，不能当作提交成功数。
- `metrics.csv` 汇总各轮数据。`rtt.csv` 保存 ICMP 样本，`throughput.csv` 保存逐秒接收速率，`per_ue.csv` 保存逐 UE 结果。每轮都有独立时间戳，同一条件多轮时应分轮分析。

## 5. 故障定位

若出现 `UL 0.000`，检查 `Detected UL Failure`、`freeze: slot`、`RLF detected` 以及 `ip route get 10.72.0.135 from <UE地址>`。本机首轮出现连续 PUSCH DTX，切换混合定时后双向恢复。不要通过降低判定标准把失败轮计入比较。若大规模运行晚点频繁，可减少 UE 数或调整 CPU 绑定后重新跑全部对照组。小规模结果须单列。

若 UE 在接入时因 NAS IDLE 以 2 退出，脚本只在正式发流前、接入截止时间内尝试重新启动该 UE。若程序未接入，先检查 `docker logs mg-amf`、`docker logs mg-smf`、`docker logs mg-gnb`，核对 SCTP、NGSetupResponse、PFCP 和各 `oaitun_ueN`。发生异常中断时执行 `bash scripts/stop.sh`。若目录中出现 `failed-*`，检查其中保留的启动日志。
