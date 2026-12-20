# 当前架构视图

整体仍在设计和接入验证阶段。[JobRunner](../../src/infrastructure/worker/jobRunner.ts) 已能执行一项领取到的任务，[单元测试](../../src/infrastructure/worker/jobRunner.test.ts)覆盖完成顺序、异常和耗时。调度、完整对话与真实渠道尚未接通。

## 从全局看

先读 [Hermes 复用边界](../adr/0015-hermes-reuse-boundaries.md)。Sayori 控制信息可见范围、授权和提交时机，模型调用、工作执行和渠道收发分别验收。[接入调查](hermes-integration.md)记录已观察到的行为，[运行时验收表](../adr/0014-runtime-evaluation.md)列出完整接入必须满足的条件。

| 路径 | 对应的架构决定 |
| --- | --- |
| 收到一条消息 | [接收与投递](../adr/0007-host-adapter.md) → [群消息筛选](../adr/0012-relevance-gate.md) |
| 没有新消息 | [主动联系](../adr/0009-proactive-contact.md)通过资格和意愿判断后，沿用相同的保存与投递约束 |
| 组织本轮对话 | [人格材料](../adr/0002-composable-instructions.md)、[身份与称呼](../adr/0011-person-platform-identity-graph.md)、[关系和心情](../adr/0004-relationship-and-mood.md)，有[获准的工作](../adr/0008-work-tools-and-administration.md)时加入核对过的结果 |
| 结束本轮 | [拟答、反思和原子保存](../adr/0006-separate-reply-and-reflection.md) → 只投递已提交的回复，故障时[暂停与恢复](../adr/0005-pause-on-storage-failure.md) |

## 架构图

| 图 | 固定什么 | 源文件 |
| --- | --- | --- |
| Sayori 与 Hermes 的分工 | 哪些由核心控制、哪些优先复用、哪些接口仍待验证 | [hermes-boundaries.d2](hermes-boundaries.d2) |
| 消息处理 DFD | 跨组件数据流、档案和权限的归属 | [sayori-message-flow.d2](sayori-message-flow.d2) |
| 消息调度时序图（备选） | 若宿主调度不满足要求，可参考固定 Worker 池在正常运行时的协作方式。暂缓自建。 | [message-scheduling.d2](message-scheduling.d2) |
| 人际身份 ER 图 | 人、平台身份、会话、成员关系和称呼偏好的关联 | [person-identity.d2](person-identity.d2) |
| 消息上下文类图 | 核心接口的归属与适配器实现关系 | [message-context.d2](message-context.d2) |

知识就近记录。同一约束只保留一个权威来源，其他文档引用它。一次变化只追踪可能受影响的图、规格和评测。

D2 源文件是设计依据。预览命令统一使用 ELK 布局。运行 `nix develop -c ./scripts/render-diagrams` 会把全部图导出到临时目录，并生成 `index.html` 作为本地预览页。也可以将输出目录作为第一个参数传入。代码没有与图对齐时，先判断是实现越界还是架构需要调整，不用生成图覆盖设计。
