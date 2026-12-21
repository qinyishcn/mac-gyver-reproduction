# 代码与数据字典

以第二批已编译副本为输入。上游提交见 [环境快照](../provenance/environment.txt)，原始代码可从 [MAC-Gyver 固定提交](https://github.com/wineslab/MAC-Gyver/tree/f8fb5e3e435c42bd4a2938981fdf12a415ff0d85) 取得。第一批和第二批插桩仍生效。第三批的[增量补丁](../patches/v2-hooks.patch)与[新模块](../src)组成完整修改，安装脚本会验证匹配点。无需同时手工应用补丁。

|位置|用途|
|---|---|
|gNB_scheduler.c|按 control 序号切换策略、释放旧预测状态、重置流表|
|gNB_scheduler_auguste.c|在原预测器产出后传递相对目标时隙偏差|
|gNB_scheduler_ulsch.c|上报解码、计时、实际提交含重传的授权|
|gNB_scheduler_ulsch_default_policies.c|原 PF 保留，给三个阶段增加相同 PRB 预算，包含 completion.h 以沿用原构建目标|
|gNB_scheduler_ulsch_freqsel_policies.c|核对注册和连续块分配方式，第三批不改频选逻辑|
|src/completion.h|flow 保存每 UE 的 HOL、历史、债务与估计误差，bid 保存候选与合法上限，ca_rx、assist、allocate_ca 分别负责回报、辅助信息和评分授权|
|src/prob.h|独立的概率、增益、队列与风险评分函数|
|scripts/common.py、run.py|网络锁、种子、配置、运行时切换、进程和排空|
|scripts/matrix.py、more.py|实验矩阵、类别和单因素对照|
|scripts/workloads.py、edge.py、sets.py|旧工作负载、真实模型和分片业务|
|scripts/process_results.py、aggregate.py|逐窗口解析、分种子和配对统计|

## 原始日志

每个网络组保留 plan.json、windows.json、scenario.json、gnb.yaml、channel.yaml、cpu、events、gnb.log、收发日志和启停日志。C 记录 wall time、模拟时间、序号、预测器、TW、N、策略。负序号是排空，0 是入网。L 标记学习状态。G 是新传，H 是所有实际授权，R 是解码结果，T 是策略执行耗时。统计资源只累计 H，重传从 H 的 round>0 提取。G 仅作新传和主动标志分析，不能再加到 H。M 与 T 是候选和调用，不能直接当作授权。

M 字段依次为时刻、RNTI、目标 slot、估计集合号、已知、探测、B、L、Q、Z、r、P0、Pm、就绪概率、债务项、队列项、成本、最终评分、预测时刻、预测大小、T、平均 PRB、m、在途量、主动标记、服务方差、时间误差尺度、剩余毫秒、K2。M 中探测项可被最低保障分覆盖。mac_evidence.csv 保存每个正式控制段各类事件的计数与首条样本，包含预热。正式统计窗口以应用生成时间单独切分。

分片业务发送日志逐行保存 UE、集合号、总字节、片数、计划时刻、开始、生成、截止、完成本地发送的时间、词数和模型结果摘要。接收记录包含 UE、集合号、片号、总片数、片长、生成与到达时刻。终端日志中的 END 表示接收器结束。使用同机时间戳，Docker 内时区不影响 epoch。
