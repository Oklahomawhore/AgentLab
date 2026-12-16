# 本地原文阅读器与记忆展示调研

[打开 RedRSI 示例](../examples/agent-atlas/index.html) · [数据模型](../examples/agent-atlas/agent-atlas.json) · [Skill 入口](../skills/map-agent-system/SKILL.md) · [制作说明](../skills/map-agent-system/references/atlas.md) · [记忆展示 SOP](../skills/map-agent-system/references/memory.md)

## 本次落实的功能

工程视图的上下文分区随角色和轨迹切换。「上下文演变」将前一次模型输入与当前输入并排展示。窄屏先显示当前输入。点击分区、未匹配项或变换规则可以核对原文、前序内容和来源。同一字段在模板中复用，不保证实际内容相同。红色斜纹表示有丢弃依据，未匹配只表示缺少对应关系。输出阶段生成摘要与下一次输入看到摘要分开记录。

「导入实际消息」追加独立输入。「导入数据」载入同版本多条样本，按同一运行中的请求顺序或明确的前序 ID 比较，区分重试、跨角色交接和并行分支。源码与实测分开。总量仅来自请求用量，所有块有 token 量时才显示比例带。源码中的裁剪规则无法证明本次触发。未接实时 Trace 或自动语义损失分析。

[上下文取证 SOP](../skills/map-agent-system/references/context.md) 说明应查哪些边界、何时停止。字段和样例见[制作说明](../skills/map-agent-system/references/atlas.md)。

## 记忆为什么这样展示

| 调研依据 | 产品决策 |
|---|---|
| [LangChain Memory overview](https://docs.langchain.com/oss/python/concepts/memory) | 用 thread、namespace 和角色说明可读范围。语义、情景和程序性记忆分别按事实、事件、规则组织。 |
| [LangGraph Persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | 将检查点和跨线程存储分开。保留对象键与版本，不能把整个持久层当作模型窗口。 |
| [Letta Memory blocks](https://docs.letta.com/v1-sdk/memory/memory-blocks) | 常驻块应展示原始值、块名及共享关系。需要检索的外部记忆另外展示。 |
| [Anthropic Context Engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) | 区分外置笔记、压缩摘要、重新读取。把实际读取位置和范围一起放在条目下面。 |
| [Agent Skills 规范](https://agentskills.io/specification) 和 [MCP Tools](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) | 同时保留 SKILL.md 原始元数据与正文。工具按原始 description、参数模式、指令、实现分层。普通文本工具使用原始声明作为依据。 |

原文可在本地按关键词检索和逐条展开。内置 RedRSI 示例包含六条仓库规则、六份 Skill 原文和七项调查动作的定义。当前入口不挂载外部 Skill。任务笔记、场景经验、看板和调查历史需有对应记录才可浏览。记忆导入仅显示记录本身，未假定全部进入模型。本版以标准 JSON、JSONL 和文本承接不同存储的导出文件，未连接线上数据库。

## VS Code

微软在[命令行文档](https://code.visualstudio.com/docs/configure/command-line#_opening-vs-code-with-urls)中提供 `vscode://file/{full path to file}:line:column`。查看器只生成 file 类深链接，使用经校验的相对路径、行列和本机目录。路径分段编码，保留 Windows 盘符。默认不把开发者绝对路径写进可分享的模型。

RedRSI 页面从本机 `agent-architecture-lab/examples/agent-atlas/index.html` 打开时，尝试按并排仓库目录生成 RedRSI-Serve 路径。其他部署环境从右上角「VS Code」填写仓库根目录。设置只保留在当前页面。文件版本由使用者确认，打开前应用当前系统和浏览器的外部协议授权。集成浏览器或无协议处理器的环境可能拦截。此时用「定位 / 复制」复制绝对文件位置，在 VS Code 的快速打开中粘贴。该模式面向本机工作区，没有实现 Remote SSH、WSL 远程 URI 映射。

## 如何复查

```sh
python skills/map-agent-system/scripts/build.py examples/agent-atlas/agent-atlas.json --check-schema -o examples/agent-atlas/index.html
node tools/check_atlas.cjs ../RedRSI-Serve
node tools/check_context.cjs
```

第三条命令完全独立于示例库，覆盖并行分支、跨角色交接、重试、缺帧和原文。第二条命令会拿每一份内置 Skill、规则和源码片段逐一比对本机仓库。不同版本可能导致行号和原文变化。可省略仓库参数只测包、模板和渲染。运行时与测试不读密钥文件。不要把未审阅的私有记录放入可分享的 JSON 或网页。
