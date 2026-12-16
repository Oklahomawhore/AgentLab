<div align="center">

# Agent Atlas（Agent Architecture Lab）

### **给 AI Agent 工程拍张 X 光片——源码级取证、上下文演变对比与零依赖 3D 离线交互图谱**

[![在线 3D 体验](https://img.shields.io/badge/Live%20Demo-3D%20%E5%B7%A5%E7%A8%8B%E5%AF%B9%E7%85%A7%E9%A1%B5-2563eb?style=for-the-badge&logo=githubpages&logoColor=white)](https://oklahomawhore.github.io/agent-architecture-lab/)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge)](LICENSE)
[![Skill v0.4.0](https://img.shields.io/badge/Skill-v0.4.0-10b981?style=for-the-badge)](skills/map-agent-system/SKILL.md)
[![离线单页](https://img.shields.io/badge/output-%E9%9B%B6%E4%BE%9D%E8%B5%96%E7%A6%BB%E7%BA%BF%20HTML-6366f1?style=for-the-badge)](skills/map-agent-system/assets/viewer.html)

[English](README.md) · **简体中文** · [在线 3D 工程对照页](https://oklahomawhore.github.io/agent-architecture-lab/) · [参与贡献](CONTRIBUTING.md)

</div>

---

**一句话**：把一份可移植的 Skill 放进你的编码助手（Claude Code / Codex / Cursor / Antigravity），给任意 AI Agent 工程拍张 X 光片——**谁在做决定、模型每一步实际收到了什么、消息从哪走到哪、哪条分支会提前收工**——然后交付一张支持 **2D / 3D、深浅主题、中英双语、能点开看源码原文** 的零依赖离线单页网页。

> **不启动目标服务 · 不装目标依赖 · 不上传代码 · 不编造 Token 数与分支概率。**

---

## 为什么需要它

读一个多 Agent 项目的代码，最容易卡在这四件事上：

- 多个角色共用一个 `Worker` 类，就以为它们是同一个 Agent；
- 提示词散落在模板、拼接函数和分支里，说不清**哪一句**真的进了这次模型调用；
- “请求已提交”“任务进了队列”“引擎跑完了”被画成一条线，实际上可能是三条不同的完成路径；
- 记忆写盘了、Skill 文件存在、工具注册了，但模型到底有没有读到、调用到，是另一回事。

这个项目把这类判断变成**有出处的图**：每条结论都能追到相对路径和行号；`build.py --repo` 会机械核验每一处引用并自动回填源码原文；拿不准的明确标成“推断”或“待核实”，不靠猜。

---

## 在线 3D 工程对照（7 个真实 Agent 系统）

直接打开 **[在线 3D 工程对照页](https://oklahomawhore.github.io/agent-architecture-lab/)**（或本地双击 [examples/showcase/index.html](examples/showcase/index.html)），在 7 个真实工程之间一键切换，支持拖动旋转、深浅主题、中英切换和 GitHub / VS Code 行号跳转：

| 工程 | 技术栈 | 建议先看 | 模型数据 |
|---|---|---|---|
| **[n8n](https://github.com/n8n-io/n8n)** | 低代码工作流 | 4 个 `agentTool` 专家如何接收编排者传入的不同字段 | [n8n.json](examples/showcase/n8n.json) |
| **[Claude Agent SDK Demos](https://github.com/anthropics/claude-agent-sdk-demos)** | Anthropic SDK | 研究员如何写笔记，分析师与写作者如何读回文件 | [claude.json](examples/showcase/claude.json) |
| **[Deep Agents](https://github.com/langchain-ai/deepagents)** | LangGraph | 点击虚线的条件通用子代理，查看注册条件 | [deepagents.json](examples/showcase/deepagents.json) |
| **[Open Deep Research](https://github.com/langchain-ai/open_deep_research)** | LangGraph | 点击压缩步骤，对比回传摘要 `compressed_research` 与 `raw_notes` | [research.json](examples/showcase/research.json) |
| **[LangChain v1 Agents](https://github.com/langchain-ai/langchain)** | LangChain | 天气工具分支与直接回答的区别 | [langchain.json](examples/showcase/langchain.json) |
| **[NanoClaw](https://github.com/nanocoai/nanoclaw)** | TypeScript | 会话续接和压缩前的归档钩子 | [nanoclaw.json](examples/showcase/nanoclaw.json) |
| **RedRSI-Serve** | 共享黑板 | 完整 9 角色黑板协作、记忆 SOP、预检修复与早退分支 | [agent-atlas.json](examples/agent-atlas/agent-atlas.json) |

此外内置 **12 种架构教学模板**（共享黑板、主管委派、多级团队、串行流水线、并行汇总、条件路由、会话移交、生成与评审、群聊协作、对等协作、辩论仲裁、单体循环），与工程事实严格隔离展示。

---

## 快速开始

### 1. 用在自己的项目里（主流程）

将 [`skills/map-agent-system/`](skills/map-agent-system/) 整个目录复制到你所用编码助手的技能目录（保留 `references/`、`assets/` 和 `scripts/`）：

- **Codex**：`~/.codex/skills/map-agent-system/`
- **Claude Code**：`~/.claude/skills/map-agent-system/`

在目标仓库开一个新会话，粘贴：

> 用 `$map-agent-system` 拆解当前工程。以一次请求从提交到返回为主线，标出决策角色、模型实际接收的上下文、共享记忆、技能接入情况和失败分支；用 `build.py --repo . --hydrate --strict-secrets` 核验所有源码引用并生成离线 `index.html`。

### 2. 用 `build.py` 核验、自动回填原文并打包（Python 3.10+ 零依赖）

```sh
# 对照本地仓库机械核验每个源码路径与行号、自动回填缺失原文、扫描疑似密钥并打包单页 HTML
python skills/map-agent-system/scripts/build.py agent-atlas.json \
  --repo /path/to/target-repo --hydrate --write-json --strict-secrets \
  -o index.html

# 把多个独立模型放进同一页横向对照
python skills/map-agent-system/scripts/build.py a.json --compare b.json c.json -o index.html

# 仅校验模式（适合 CI 或编码助手自愈修正闭环）
python skills/map-agent-system/scripts/build.py agent-atlas.json --repo . --lint --check-schema --json-report
```

### 3. 一键叠加真实运行轨迹（OTel / OpenAI / Anthropic 日志）

```sh
python skills/map-agent-system/scripts/import_trace.py otlp-spans.json \
  --model agent-atlas.json --step-map llm.plan=plan -o runs.json
```

然后在页面右上角点 **导入数据 → 导入多轮轨迹 JSON**，即可在内存中将实测消息与 Token 增量叠加到静态模板上进行对照。

---

## 它是怎么工作的

```text
你的编码助手 + map-agent-system Skill (v0.4.0)
        │  读源码、追字段、标出处
        ▼
  agent-atlas.json  (agent-atlas/2)
        │  build.py --repo . --hydrate --strict-secrets（零依赖标准库）
        ▼
    index.html  (离线单页 2D/3D 查看器 · 深浅主题 · 中英双语 · 严格 CSP)
        ▲
        │  可选：本机内存临时叠加（不改写静态事实）
  OTel / OpenAI / Anthropic 运行日志（import_trace.py）
```

---

## 本地回归测试

```sh
python tools/check_build_cli.py
node tools/check_atlas.cjs
node tools/check_context.cjs
node tools/check_showcase.cjs
```

---

## 文档导航

| 想看什么 | 去这里 |
|---|---|
| 页面操作和源码跳转 | [运行说明](docs/atlas-runtime.md) |
| 数据契约、导入格式、3D 与多项目打包 | [Atlas 制作约定](skills/map-agent-system/references/atlas.md) · [JSON Schema](skills/map-agent-system/assets/atlas.schema.json) |
| 提示词和工具怎么取证 | [上下文取证](skills/map-agent-system/references/context.md) · [取证反例清单](skills/map-agent-system/references/discovery.md) |
| 记忆按什么口径展示 | [记忆展示 SOP](skills/map-agent-system/references/memory.md) |
| 设计方案与调研报告 | [v2 方案](docs/agent-atlas-v2.md) · [展示层调研](docs/agent-atlas-research.md) · [Skill 运行调研](docs/skill-runtime-research.md) |

---

## 许可证

本项目采用 [MIT 许可证](LICENSE)；单独分发 Skill 时请保留目录内的 [LICENSE](skills/map-agent-system/LICENSE)。第三方源码内容各自按其许可使用，见 [样例来源与许可](examples/showcase/NOTICES.md)。
