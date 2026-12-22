# 文件变更清单

以下路径相对本地完整树 MAC-Gyver。分配函数通过原有注册表添加。安装器每次从相邻的 batch-v2 读取六个基准文件并生成副本中的修改，避免反复插入。完整修改树保留在实验目录中。公开仓库提供全部增量源码和逐文件注入程序。

|修改的文件|内容|
|---|---|
|openair2/LAYER2/NR_MAC_gNB/gNB_scheduler.c|策略切换、重置、接收当前通知和可用资源记录|
|openair2/LAYER2/NR_MAC_gNB/gNB_scheduler_auguste.c|只记录已有预测，不更改准入和预测器|
|openair2/LAYER2/NR_MAC_gNB/gNB_scheduler_ulsch.c|RLC 接收、反馈、授权、策略分派和影子 CCE 隔离|
|openair2/LAYER2/NR_MAC_gNB/gNB_scheduler_ulsch_default_policies.c|末尾包含新策略，保留原 PF 函数体|
|openair2/LAYER2/nr_pdcp/nr_pdcp_oai_api.c|UE 端已发生业务通知|
|openair2/MAC_EMULATOR/macemu_ue.c|发送及重传时间与 UCI 标识|

新增 [source](../source/) 的 ca_api.h、ca_math.h、ca_policy.h、ca_state.h、ca_tx.h、ca_air.h、ca_wire.h。ca_settings.h 从配置自动生成。实验文件包括下列各部分。

- [scripts](../scripts/) 中 setup.sh、start.sh、stop.sh、install.py、run.py、formal.sh、package.py 是本次新增，compile.sh 来自原环境。common.py、proactive.py、workloads.py、edge.py 在副本中调整检查路径、策略范围、端口、等待时间和并发日志。traffic.py 为原启动依赖。
- [analysis](../analysis/) 中 parse.py 从事件还原各日志，aggregate.py 计算配对与区间，audit.py 检查晚学习与关联，harq_audit.py 摘出异常，plot.py 和 tables.py 生成图和表。all.sh 用于全量处理，redraw.sh 用于仅从公开数据重绘。
- [tests](../tests/) 中 math.c 验证公式、单调性、时间线、单位、去重、Z、空授权和受限竞争排序。check.py 对每个实际窗口验证运行路径、因果性、样本、时序、RB 上限和反馈。preflight.py 检查两个预实验负载，verify.py 校验正式覆盖、图表及实际决策示例。
- [config](../config/) 提供预算、轮换、样本数与一个正式运行的配置样本。各组实际配置保存在对应原始目录，SHA256 见 [provenance](../provenance/)。
- [evidence](../evidence/) 提供运行状态、测试输出、全量集合与事务压缩文件。10 UE、重复 0 的三张详细日志和异常案例可直接对应正文。paths-before-fix.json 是修复跨帧标记前的路径检查，最终预实验以 pilot-1.json、pilot-10.json 为准。
