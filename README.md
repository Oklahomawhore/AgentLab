# Agent Architecture Lab

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue) ![Skill v0.3.0](https://img.shields.io/badge/Skill-v0.3.0-green) ![离线单页](https://img.shields.io/badge/output-offline%20HTML-lightgrey)

**一句话**：给一个 Agent 工程拍张 X 光片——谁在做决定、模型实际收到了什么、消息从哪走到哪、哪条分支会提前收工——然后交付一张能点开看源码原文的离线网页。

[**打开 3D 工程对照页**](examples/showcase/index.html) · [打开 RedRSI 单页](examples/agent-atlas/index.html) · [旧版 LikeC4 图](examples/redrsi-map/index.html)

## 为什么需要它

读一个多 Agent 项目的代码，最容易卡在这几件事上：

- 多个角色共用一个 `Worker` 类，就以为它们是同一个 Agent；
- 提示词散落在模板、拼接函数和分支里，说不清**哪一句**真的进了这次模型调用；
- "请求已提交""任务进了队列""引擎跑完了"被画成一条线，实际上可能是三条不同的完成路径；
- 记忆写盘了、Skill 文件存在、工具注册了，但模型到底有没有读到、调用到，是另一回事。

这个项目把这类判断变成**有出处的图**：每条结论都能追到文件和行号；拿不准的明确标成"推断"或"待核实"，不靠猜。它不替你运行系统，只帮你把源码里的可能性理清楚。

## 你能拿到什么

- **一份事实文档** `agent-atlas.json`：按 `agent-atlas/2` 契约记录角色、步骤、请求、消息片段、工具、Skill、记忆、字段传递和源码位置。可编辑、可 diff、可跨提交对比。
- **一个单文件网页** `index.html`：2D / 3D 都能看，双击就能打开，不依赖服务端或网络；数据和查看器都内嵌在页面里。
- **一份可移植的 Skill**：[`skills/map-agent-system/`](skills/map-agent-system/)。放进你用的编码助手，让它按统一的取证规矩干活，而不是每次自由发挥。
- **可直接对照的样例**：7 个工程模型（n8n、Claude SDK、Deep Agents、Open Deep Research、LangChain、NanoClaw、RedRSI-Serve）和 12 种架构教学模板。教学模板与工程图分开展示，避免把"课件里的角色"当成项目事实。

## 快速开始

### 1. 只想看看效果

打开 [3D 工程对照页](examples/showcase/index.html)，在多个工程之间切换；拖动旋转、Shift + 拖动平移，点角色或步骤看对应上下文，也可以切回 2D。
想看单个项目的完整取证过程，打开 [RedRSI 单页](examples/agent-atlas/index.html)。操作说明见 [样例入口](examples/showcase/README.md)和[运行与源码跳转](docs/atlas-runtime.md)。

### 2. 用在自己的项目里（主流程）

**第一步**：把整个 [`skills/map-agent-system/`](skills/map-agent-system/) 目录复制到你所用编码助手的技能目录，保留 `references/`、`assets/` 和 `scripts/`。例如 Codex 可以放在 `~/.codex/skills/map-agent-system/`；已有同名目录时先比较本地修改，别直接覆盖。

**第二步**：在目标仓库开一个新会话，粘贴这段话：

> 用 $map-agent-system 拆解当前工程。以一次请求从提交到返回为主线，标出决策角色、模型实际接收的上下文、共享记忆、技能接入情况和失败分支，生成一张能回看证据的本地网页。

**第三步**：拿到 JSON 和 HTML 后，先看两件事——分析范围写的是什么，证据缺口写了什么。图里区分"只有声明""源码支持的可能路径""推断""待核实"；源码只能说明哪些路径**可能**发生，某次请求实际走过哪条路，需要你导入运行记录才能确认。

整个过程用宿主的搜索和读文件能力，**不启动目标服务、不安装目标依赖、不需要额外模型密钥**。

### 3. 已经有 JSON，或者想自己改模型

用 Python 3.10+ 标准库打包（把 `SKILL_DIR` 换成实际技能目录）：

```sh
python SKILL_DIR/scripts/build.py agent-atlas.json -o index.html

# 把多个独立模型放进同一页对照
python SKILL_DIR/scripts/build.py a.json --compare b.json c.json -o index.html

# 可选：加 JSON Schema 校验，需先 pip install jsonschema
python SKILL_DIR/scripts/build.py agent-atlas.json --check-schema -o index.html
```

不加 `--check-schema` 时，打包脚本也会检查 ID、引用、路径和必填结构。没有 Python 环境时，直接打开 [`viewer.html`](skills/map-agent-system/assets/viewer.html)，用「导入数据 → 打开架构模型 JSON」。浏览器单文件导入上限为 **16 MiB**。

改完仓库自带的样例，可以跑回归检查：

```sh
node tools/check_atlas.cjs
node tools/check_showcase.cjs
# 传入本地 RedRSI-Serve 检出目录，还会逐条核对源码行和原文
node tools/check_atlas.cjs ../RedRSI-Serve
```

## 打开页面后看什么

| 你想知道 | 去哪里找 |
|---|---|
| 谁说了算、谁能改团队 | 总览里的角色卡和关系连线；点角色看职责和权限 |
| 模型这次到底看到了什么 | 点步骤 → 提示词与分段；「查看完整模板」核对 system / user 原文 |
| 一段信息怎么从上一位角色跑到下一位 | 「信息传递」和字段传递说明，含筛选、窗口、重读依据 |
| 哪些失败会提前返回 | 「运行时序」看互斥分支、早退和异步回执 |
| 某项能力是真接入还是只写了文件 | 工具、Skill 面板里区分声明、加载、注入指令和可调用 |
| 记忆里存了什么、谁有权读 | 记忆条目按类型展开，带隔离范围和读写依据 |

页面右上角的「VS Code」可以填你本机的仓库根目录，之后源码位置可跳到本地文件；这个设置只留在当前页面，**不会写进模型**。需要对照真实请求时，用「导入实际消息」或「导入多轮轨迹」临时叠加记录；导入内容只在本页内存中，清除后恢复内置样例。没有导入时看到的是源码推演，不是实测数据。

## 它是怎么工作的

```text
你的编码助手 + map-agent-system Skill
        │  读源码、追字段、标出处
        ▼
  agent-atlas.json  (agent-atlas/2)
        │  build.py 打包，不执行目标代码
        ▼
    index.html  (离线单页查看器)
```

Skill 规定"怎么查、什么才算证据、什么时候停"，模型负责认出不同框架里的角色和业务意图，查看器只负责画。运行数据另算一层：可以叠上去帮助对照，但不能反过来改写源码里的事实。

**它明确不做的事**：不是通用静态扫描器，不保证对任意仓库自动完整恢复；不启动目标、不上传仓库、不连绘图服务；没有运行记录时不编造 Token 数、分支频率或延迟。

## 怎么把结果调准、调小、调快

### 取证：先缩小，再逆查，再找反例

- 先钉死 **commit、入口和一条任务主线**，别一上来就画全仓全景图。
- 从**最终的模型调用**倒着追 system / user 是从哪拼出来的；从**提交和入队点**正着追到回执。提交、入队、执行、完成分别算事件。
- 每条边都问一句"哪行代码能挡住它？"开关、早退、覆盖、第二路加载，往往才是关键分支。
- 工具"存在"和"被调用"分开；记忆"写盘"和"读回"分开；Skill"有目录"和"指令注入"分开。只用有依据的标签：声明 / 可能 / 推断 / 待核实。
- 主动找一条反例。能回答当前问题、再加普通调用也不改变答案时就可以停手；对大仓按子系统展开并写明未覆盖的入口。

### 体积与性能

- 源码位置优先用 `sources` 里的相对路径 + 行号引用，长原文只保留允许公开的必要片段。模型不是代码备份。
- 大项目按子系统拆成多个 JSON；需要放一页时用 `--compare`，每个模型独立校验，不要因为并列展示就虚构跨项目关系。
- 超过浏览器 16 MiB 导入上限时，先减原文、再拆项目。
- 重新生成时沿用稳定 ID，把"事实变化"和"纯布局变化"分开看，避免 review 时被排版噪音淹没。

### 分享前的安全检查

- JSON 和 HTML 都会内嵌原文：密钥、环境变量值、私有路径、用户数据、第三方私密内容、宿主的隐藏指令都不要写进去。敏感内容只留出处和缺失说明。
- 对外分享时**另建一份删除私密正文的版本重新构建**，不要只在界面上折叠。
- 不把开发者本机绝对路径写进模型；VS Code 根目录让阅读者自己填。
- 旧版 LikeC4 页面可能引用远程字体或图标；离线分发参见[建模约定](skills/map-agent-system/references/profile.md)里的 CSP 处理和[许可声明](examples/redrsi-map/LIKEC4-LICENSE.txt)。

### 反过来优化你自己的 Agent 架构

图不是只看热闹。看到下面这些情况，可以直接拿回去改代码：

| 图里出现 | 该怀疑什么 | 通常怎么改 |
|---|---|---|
| 同一份信息从多条路进入同一提示 | 上下文重复、膨胀 | 固定片段 ID，收紧窗口，改为按需重读 |
| 消费者要的字段在某条分支拿不到 | 字段丢失或契约不一致 | 补字段、收紧契约，或显式重读；先排除默认值和其他通道 |
| 一次提交有两条不同的完成路径 | 早退、异步回执、等待方收尾 | 分别画同步返回、异步回执和状态更新，核对等待方是否都覆盖 |
| 工具 / Skill 只有声明没有接入 | 能力边界不清 | 要么补上发现和启用路径，要么在文档里标明"仅声明" |

这些都是**检查线索**，不是结论。没有运行数据时，不要写"实际浪费了多少 Token"或"哪条边最热"。

## Roadmap

### 已经能用（Skill v0.3.0）

- Skill + `agent-atlas/2` JSON + 单文件查看器；2D / 3D、共享黑板、12 种教学模板、7 工程对照页。
- 本地导入消息、多轮轨迹和记忆条目；VS Code 源码跳转；打包校验与仓库回归脚本。
- 保留旧版 LikeC4 入口和 DSL 样例，已有模型不用重画。

### 接下来

1. **把观测层做实**：按 revision 配对 OTel 或本地运行记录，统一边命中率、重试、耗时的口径；缺测和关联失败要看得见，不能把某次路径反写成静态事实。设计见 [v2 方案](docs/agent-atlas-v2.md)。
2. **补齐交互**：跨视图固定选择、字段逐项差异、点行号跳 IDE、上下文局部导出、窄屏适配。
3. **做质量闭环**：拿未见过的仓库盲评——自研队列、标准 SDK 交接、条件路由，以及只有普通 API 客户端的反例。失败集中在词汇就改模板，集中在能力判断就补反例；只有反复出现且可机械判定的错误才加小检查器。
4. **扩充模板库**：事件订阅、动态组队、规划重排，继续与工程图分开展示。
5. **发布与兼容**：锁定查看器与 LikeC4 版本，补持续校验和跨宿主回归，明确离线内容安全策略与第三方许可。

### 更远的研究线（当前不是产品）

自动静态分析器按 M1（Python 静态分析）→ M2（受限 Agent 补全）→ M3（跨框架 + 运行时覆盖层）推进，见[架构草案](docs/architecture.md)和[开源调研](docs/research.md)。仓库目前只有契约、样例和校验脚本，**没有可运行的扫描器**，别把研究稿当成已实现功能。

## 文档导航

| 想看什么 | 去这里 |
|---|---|
| 页面操作和源码跳转 | [运行说明](docs/atlas-runtime.md) |
| 数据契约、导入格式、3D 与多项目打包 | [Atlas 制作约定](skills/map-agent-system/references/atlas.md) · [JSON Schema](skills/map-agent-system/assets/atlas.schema.json) |
| 提示词和工具怎么取证 | [取证反例清单](skills/map-agent-system/references/discovery.md) |
| 记忆按什么口径展示 | [记忆展示 SOP](skills/map-agent-system/references/memory.md) |
| 旧版 LikeC4 建模与 DSL | [建模约定](skills/map-agent-system/references/profile.md) · [旧版指南](docs/guide.md) |
| 为什么这样选型、调研过什么 | [展示层调研](docs/agent-atlas-research.md) · [Skill 运行调研](docs/skill-runtime-research.md) |
| 历史设计稿（研究材料） | [README-v0](README-v0.md) · [README-design](README-design.md) |

## 目录结构

```text
skills/map-agent-system/   # 唯一需要复制到其他项目的分发包
├── SKILL.md               # 触发条件与主流程
├── assets/                # JSON Schema、查看器、LikeC4 模板
├── references/            # 取证、建模、记忆展示约定
└── scripts/build.py       # 把 JSON 打包成单页 HTML
examples/
├── showcase/              # 7 工程对照页与各自模型
├── agent-atlas/           # RedRSI 完整样例
├── redrsi-map/            # 旧版 LikeC4 模型与页面
└── redrsi/                # 早期分析契约样例
docs/                      # 设计、调研与运行说明
tools/                     # 本地回归检查脚本
schemas/                   # 早期分析契约
```

## 许可证

本项目采用 [MIT 许可证](LICENSE)；单独分发 Skill 时请保留目录内的 [LICENSE](skills/map-agent-system/LICENSE)。第三方源码内容各自按其许可使用，见 [样例来源与许可](examples/showcase/NOTICES.md) 和 [LikeC4 许可声明](examples/redrsi-map/LIKEC4-LICENSE.txt)。
