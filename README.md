<div align="center">
<h1>requires-port4cj</h1>
</div>

<p align="center">
<img alt="release" src="https://img.shields.io/badge/release-v0.1.0-brightgreen" style="display: inline-block;" />
<img alt="cjc" src="https://img.shields.io/badge/cjc-v1.0.5%2B-brightgreen" style="display: inline-block;" />
<img alt="cjcov" src="https://img.shields.io/badge/cjcov-100.0%25-brightgreen" style="display: inline-block;" />
<img alt="state" src="https://img.shields.io/badge/state-%E5%AD%B5%E5%8C%96-brightgreen" style="display: inline-block;" />
<img alt="domain" src="https://img.shields.io/badge/domain-OHOS%2FCloud-brightgreen" style="display: inline-block;" />
</p>

## 介绍

`requires-port4cj`（中心仓模块与根包名 `requires_port`）是 [unshiftio/requires-port](https://github.com/unshiftio/requires-port) **1.0.0** 的纯仓颉移植，用于判断给定协议与端口组合在 URL 中是否需要显式保留端口号（例如 `http:80` 可省略、`http:8080` 需保留）。

本库对应 [Cangjie-TPC/TPC-Resource](https://gitcode.com/Cangjie-TPC/TPC-Resource/blob/main/TPC-LIST.md) 适配清单中的 `requires-port`，并作为 [url-parse4cj](https://github.com/endermiteDOTcn/url-parse4cj) 的独立 `cjpm` 中心仓依赖维护。

### 项目特性

- 提供 `required(port, protocol): Bool`，支持 `Int64`、`Float64` 与 `String` 三种端口输入重载。
- 支持 `http`、`https`、`ws`、`wss`、`ftp`、`gopher`、`file`，保留上游大小写敏感匹配、数字字符串解析（十进制、小数、科学计数法、`0x`/`0o`/`0b`、ECMAScript 空白）与未知协议规则。
- 仅依赖仓颉标准库，零外部运行时依赖；原生单测行覆盖率 **100.00%**（68/68，SDK 1.2.1）。

### 项目计划

- **已完成**：完成 `requires-port` 1.0.0 行为对齐实现、9 项原生单测、八种子上游差分验证（零差异）、Windows x86_64 / Linux x86_64 / Linux AArch64 / macOS ARM64 六版 SDK 兼容性验证，以及仓颉中心仓 `requires_port` 1.0.0 制品发布。
- **当前阶段**：按 Cangjie-TPC 毕业前版本号 `<1.0.0` 规范将本项目孵化版本定为 `0.1.0`（移植行为对齐上游 `requires-port 1.0.0`），推进 Cangjie-TPC 社区收录评审。
- **后续维护**：随新版本仓颉 SDK 持续验证兼容性；跟踪上游安全通告与社区 issue，按需补充 OpenHarmony/HarmonyOS 真机验证。

## 项目架构

本库为单模块纯仓颉静态库（根包 `requires_port`），按职责划分源码、单元测试、独立消费示例、验证脚本与上游对照快照：

- `src/requires_port.cj`：公开 `required` 重载与私有 ECMAScript 数字字符串解析逻辑。
- `src/requires_port_test.cj`：同包标准单元测试（`std.unittest`）。
- `examples/basic/`：独立可执行消费端，检验公开导入与静态库链接。
- `scripts/check_upstream.cjs`：读取 `requires-port/index.js` 计算上游期望值并与仓颉输出做差分比对。

### 源码目录

```text
requires-port4cj/
├── cjpm.toml                       # 模块配置（包名 requires_port）
├── README.md                       # 项目说明
├── README.OpenSource               # 上游开源溯源与许可清单
├── CHANGELOG.md                    # 版本变更记录
├── LICENSE                         # MIT 许可证（保留上游版权）
├── src/
│   ├── requires_port.cj            # 公共接口及私有转换函数
│   └── requires_port_test.cj       # 仓颉标准单元测试（9 项）
├── examples/basic/                 # 独立消费端示例模块
│   ├── cjpm.toml
│   └── src/main.cj
├── doc/
│   ├── feature_api.md              # 接口与参数说明
│   ├── porting.md                  # 上游来源、结构与移植决策
│   ├── validation.md               # 多版本回归、覆盖率与复现方法
│   └── validation-results.json     # 机器可读验证汇总
├── scripts/check_upstream.cjs      # 对照上游 JavaScript 的验证脚本
└── requires-port/                  # 保留的上游源码、测试和许可证快照（仅溯源与对照）
```

### 接口说明

核心接口为根包导出的 `required(port, protocol): Bool`（`Int64` / `Float64` / `String` 三个重载）。完整签名、边界规则与默认端口表见 [API 文档](doc/feature_api.md)。

| 协议 | 可省略的默认端口 |
| --- | --- |
| `http`、`ws` | `80` |
| `https`、`wss` | `443` |
| `ftp` | `21` |
| `gopher` | `70` |
| `file` | 任意端口均返回 `false` |
| 其他协议 | 非零且非 NaN 的端口返回 `true` |

## 使用说明

### 引入与安装

从仓颉中心仓引入（推荐，[中心仓索引](https://pkg.cangjie-lang.cn/registry/index/re/qu/requires_port)）：

```toml
[dependencies]
requires_port = "1.0.0"
```

如需从本地源码路径依赖（例如 SDK 1.0.5 环境）：

```toml
[dependencies]
requires_port = { path = "../requires-port4cj" }
```

### 编译构建与验证

加载仓颉 SDK 环境后，在本仓库根目录执行：

```shell
cjpm clean
cjpm build
cjpm test
cjpm build -g
cjpm test -g
```

运行独立示例：

```shell
cd examples/basic
cjpm clean
cjpm run
cjpm run -g
```

运行上游行为对照（需 Node.js，每次执行 11,970 次比较）：

```shell
node scripts/check_upstream.cjs
```

`UPSTREAM_SEED` 可指定 `0` 至 `4294967295` 的非空十进制数字串（默认 `20261021`）。完整八种子复现方法、覆盖率命令与历史验收记录见 [兼容性验证报告](doc/validation.md)。

### 功能示例

#### 判断协议是否需要显式端口

示例代码（对应 `examples/basic/src/main.cj`）：

```cangjie
import requires_port.required

main() {
    println(required("8080", "http"))
    println(required(80, "http"))
    println(required("443", "https://example.com"))
    println(required("8080", "file"))
}
```

执行结果：

```text
true
false
false
false
```

## 约束与限制

- **最低 SDK 版本**：`cjc-version = "1.0.5"`；使用中心仓依赖声明建议 SDK `1.1.0` 及以上。
- **已验证平台与 SDK**：Windows x86_64、Linux x86_64（Ubuntu / WSL2）与 Linux AArch64（Ubuntu 24.04.5 chroot），覆盖 SDK `1.0.5 / 1.1.0 / 1.1.3 / 1.1.5 / 1.2.0 / 1.2.1`（release/debug 构建、9/9 单测、示例、双库消费端及八种子零差异对照）。
- **[macOS ARM64 实机回归](doc/validation.md#macos-arm64)** 覆盖上述六版 SDK，使用 Apple ld 和 `-no_fixup_chains`。两种模式共执行 108 次单测，八种子共 574,560 次比较，零差异。
- **未验证范围**：尚未实测 OpenHarmony/HarmonyOS 真机及跨 SDK 二进制混用。
- **行为与维护边界**：端口与协议匹配严格对齐上游 `requires-port 1.0.0`（包括大小写敏感、空端口/NaN/非法字符串返回 `false`、负数/越界值沿用上游规则）。上游仓库最后提交时间为 2023-01 且无公开高危漏洞，后续仓颉移植版本由本仓库维护者独立维护。

## 开源协议

采用 [MIT License](LICENSE)，完整保留上游版权与许可证声明。上游开源溯源信息见 [README.OpenSource](README.OpenSource)。

## 参与贡献

- **维护者 / Committer**：
  - `endermite`（GitHub: `endermiteDOTcn`，AtomGit/GitCode: `King_king178`，联系邮箱：`endermite@endermite.cn`）
  - `cyh666`（AtomGit/GitCode: `xuejie20041108`）
  - `gcw_kMd990Oo`（AtomGit/GitCode: `gcw_kMd990Oo`）

欢迎提交 Issue 与 PR。修改接口或解析逻辑时，请同步更新单元测试与文档，并运行 `cjpm test` 及 `node scripts/check_upstream.cjs` 验证兼容性。
