# 用 TypeScript 实现人格接入核心

人格接入、关系图、SQLite 档案和后台命令使用 TypeScript，运行在 JavaScript 运行时上。当前先做 Bun 原型，Node 作为兼容基线。Hermes、Matrix 和其他模型平台通过 adapter 或本地协议接入，核心不依赖 Hermes 的 Python 内部 API。Haskell 和 Rust 暂不进入核心，除非后续出现明确的性能、隔离或正确性需求。

用最小 Matrix、SQLite 和 Hermes 调用链比较 Bun 与 Node 的依赖兼容性、启动速度和失败行为。只要 Matrix 加密、SQLite 原子事务、Hermes adapter 或 Nix 部署有一项关键能力在 Bun 上出现未解决问题，就选 Node 作为正式运行时。Bun 可以继续作为开发工具，核心不保留兼容分支。Deno 暂不作为首个原型目标。

具体的 SQLite 驱动、Matrix SDK、进程划分和操作系统权限隔离仍待验证。NixOS 与 Home Manager 模块固定选定的运行时、依赖锁文件和服务配置，个人档案、账号与密钥留在只读安装包之外。最小原型的验收范围见[运行时评估](0014-runtime-evaluation.md)。
