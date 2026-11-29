# [0.1.0]

## Feature

+ 遵循 Cangjie-TPC 孵化阶段版本号 `<1.0.0` 规范，以 `0.1.0` 作为社区孵化版本（行为对齐上游 `requires-port` 1.0.0）。
+ 补齐 Cangjie-TPC 规范要求的根目录 `README.OpenSource`、README 模板结构、共同维护者/Committer 信息及 `cjpm.toml` 展示元数据。
+ 验证六个 SDK（1.0.5、1.1.0、1.1.3、1.1.5、1.2.0、1.2.1）在 Windows x86_64、Linux x86_64（WSL2）及 Linux AArch64 的 release/debug 构建、单测、示例及双库消费端集成。
+ 上游对照脚本支持 `UPSTREAM_SEED`，在入口校验非空十进制 uint32；保持默认种子并记录八种子 release 对照结果。
+ 2026-11-26 已将 `requires_port` `1.0.0` 发布至仓颉中心仓并通过匿名拉取验证。

## Bugfix

+ 将协议后缀测试的域名改为 `localhost`，消除 `cjlint` 强制项 G.OTH.03，同时保持端口判断断言不变。

## Remove

+ 无。

<br>

# [1.0.0]

## Feature

+ 基于 `unshiftio/requires-port` 1.0.0 创建纯仓颉移植，根包名 `requires_port`。
+ 提供 `required` 的 `Int64`、`Float64` 和 `String` 三个重载，保留上游协议、默认端口与数字字符串判断规则。
+ 添加仓颉单元测试（9 项）、独立示例、API/移植文档和上游行为对照脚本。

## Bugfix

+ 无。

## Remove

+ 无。
