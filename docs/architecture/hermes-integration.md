# Hermes 接入调查

2026-12-20 · Hermes Agent 0.21.5 · [源码版本 f97608f](https://github.com/NousResearch/hermes-agent/tree/f97608f178d1ffeca59860195ab7da295f7c8e5f)

这份记录解释[复用边界](../adr/0015-hermes-reuse-boundaries.md)的依据。实验使用临时配置、虚构消息与模拟模型响应，直接调用请求处理器，收发实验使用替身。没有连接真实模型或 Matrix。下列观察只适用于所测版本和配置，不能作为端到端验收结果。

## 哪些信息到了模型

依次执行拟答、反思、下一轮拟答，给每次输入和输出放入不同的虚构标记。在模型请求发出前检查消息和工具列表，额外统计标题生成等辅助请求。

| 对照 | 观察 |
| --- | --- |
| 三次运行复用同一个 `session_id`，关闭内置记忆 | 最后一轮拟答仍带有反思输入和此前输出。 |
| 分开运行，关闭内置记忆与用户资料，清空 API Server 工具集 | 三次主请求均未带入此前的输入输出标记，工具数为零。 |
| 独立运行并提供自定义 `SOUL.md` | 请求仍包含 Hermes 帮助说明和当前 profile 信息。关闭环境探测后仍可见。 |
| 关闭 `auxiliary.title_generation.enabled` | 这组三次独立运行的模型请求从六次减到三次。 |
| 用 `call_llm` 分别提交相同的三组材料 | 三次请求中的 `messages` 与给定内容一致，均无工具。该函数属于内部 Python 接口，需评估版本维护、重试和回退行为。 |

仅检查模型最终说了什么，会漏掉它已经看到却没有说出口的信息。宿主的上下文选择插件出错时还可能退回原始请求。复核入口见 [系统提示装配](https://github.com/NousResearch/hermes-agent/blob/f97608f178d1ffeca59860195ab7da295f7c8e5f/agent/system_prompt.py)、[上下文选择](https://github.com/NousResearch/hermes-agent/blob/f97608f178d1ffeca59860195ab7da295f7c8e5f/agent/conversation_loop.py) 和 [辅助客户端](https://github.com/NousResearch/hermes-agent/blob/f97608f178d1ffeca59860195ab7da295f7c8e5f/agent/auxiliary_client.py)。

## 谁知道一次请求是否已经执行

在 [`POST /v1/runs` 处理器](https://github.com/NousResearch/hermes-agent/blob/f97608f178d1ffeca59860195ab7da295f7c8e5f/gateway/platforms/api_server_runs.py) 中，首次提交执行了一次模拟任务。在同一作用域内，用相同的 `Idempotency-Key` 和相同请求重放，换进程后仍取回原 `run_id` 和已完成的结果，没有新增执行。同一键换请求内容返回 409。

这次 [运行记录](https://github.com/NousResearch/hermes-agent/blob/f97608f178d1ffeca59860195ab7da295f7c8e5f/gateway/platforms/api_server_run_idempotency.py) 的保留期为 24 小时。模拟数据库无法打开时，存储退回内存，`runs_idempotency.durable` 为假。不能把这项保证外推到其他模型接口、执行中断的工具、Sayori 档案事务或渠道投递。

## 谁能拦住消息

| 复核位置 | 观察与风险 |
| --- | --- |
| [MatrixAdapter](https://github.com/NousResearch/hermes-agent/blob/f97608f178d1ffeca59860195ab7da295f7c8e5f/plugins/platforms/matrix/adapter.py) | 使用内存同步游标，`_absorb_sync` 在分发前推进位置。模拟分发失败仍返回新位置。启动前十秒的事件被跳过，前一秒的事件进入文本处理。 |
| [会话键](https://github.com/NousResearch/hermes-agent/blob/f97608f178d1ffeca59860195ab7da295f7c8e5f/gateway/session.py) 与 Matrix 文本接收 | 默认群聊按人分键，关闭按人分键后线程仍可分开。提及过滤和默认 0.6 秒的文本合并可能先于分类。宿主会话串行仍需另验按房间逐条分类。 |
| [入口钩子](https://github.com/NousResearch/hermes-agent/blob/f97608f178d1ffeca59860195ab7da295f7c8e5f/gateway/run_inbound.py) | `pre_gateway_dispatch` 明确返回 `skip` 时会丢弃事件，模拟调用抛错时返回原事件。 |
| [后台记忆同步](https://github.com/NousResearch/hermes-agent/blob/f97608f178d1ffeca59860195ab7da295f7c8e5f/agent/memory_manager.py) 与 [最终投递](https://github.com/NousResearch/hermes-agent/blob/f97608f178d1ffeca59860195ab7da295f7c8e5f/gateway/platforms/base.py) | `MemoryManager.sync_all` 在后台执行。模拟 Hermes 自身的投递记录写入失败，`send_final_ledgered` 仍调用了一次发送替身。此实验没有写入 Sayori 的档案库。 |

## 仍需验证

按[运行时验收表](../adr/0014-runtime-evaluation.md)检查真实接口的身份与权限、加密收发、附件和故障恢复。尤其要覆盖分类已返回但结果还没保存、工具已经执行但没有收到结果、Matrix 已接受投递但本地没收到回执这三个时刻。实验只用虚构标记，日常排障不记录正文、附件或私人档案。
