# 当前架构视图

状态：设计稿，尚未实现。

这页汇总当前有效的跨模块视图。领域行为由[决策记录](../adr/0002-composable-instructions.md)和[规格与验收](../adr/0014-runtime-evaluation.md)表达。

| 图 | 固定什么 | 源文件 |
| --- | --- | --- |
| 消息处理 DFD | 跨组件数据流、档案和权限的归属 | [sayori-message-flow.d2](sayori-message-flow.d2) |
| 消息调度时序图 | 持久收件箱、按会话调度和固定 Worker Pool 的协作 | [message-scheduling.d2](message-scheduling.d2) |
| 人际身份 ER 图 | 人、平台身份、会话、成员关系和称呼偏好的关联 | [person-identity.d2](person-identity.d2) |
| 消息上下文类图 | 核心接口的归属与适配器实现关系 | [message-context.d2](message-context.d2) |

知识就近记录。同一约束只保留一个权威来源，其他文档引用它。一次变化只追踪可能受影响的图、规格和评测。

D2 源文件是设计依据。预览命令统一使用 ELK 布局。运行 `nix develop -c ./scripts/render-diagrams` 会把全部图导出到临时目录，并生成 `index.html` 作为本地预览页。也可以将输出目录作为第一个参数传入。代码没有与图对齐时，先判断是实现越界还是架构需要调整，不用生成图覆盖设计。
