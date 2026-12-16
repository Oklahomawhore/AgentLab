# Skill 和本地可视化 runtime 选型

调研于 2026-12-16。评估任务为“已有编码 Agent 读取任意工程，产出可重复更新、可本地交互阅读的 Agent 架构解剖图”。原先方案的静态解析器对照保留在[第一轮调研](research.md)，本轮不再把语言解析覆盖率作为选型指标。

## 决策摘要

采用 **Agent Skills 标准目录 + LikeC4 原生 DSL 的 Agent 词表 + LikeC4 自带交互页面**。先维护 Markdown 约定和声明式模板。每个项目的唯一事实来源是可编辑的 `agent-map.c4`。宿主 Agent 完成源代码调查，LikeC4 负责语法、布局、检索和交互。生成物由浏览器本地打开。首次获取构建工具需要可用的包源或预置依赖。

优先级从高到低为本地交付、已有宿主可直接写、领域表达力、同一模型多视角、证据可见、实现与运维成本、扩展性。只要已有引擎可以表达核心任务，就接受其交互细节和构建依赖。若改为“无构建、浏览器拖入任意 DSL 即时渲染”，需要重新评估，现有验证覆盖的是本地编译模式。

## 1. 最值得复用的开源项目

| 候选 | 实际检查到的能力 | 采纳范围与取舍 |
|---|---|---|
| [LikeC4](https://github.com/likec4/likec4) · [MIT](https://github.com/likec4/likec4/blob/main/LICENSE) | 自定义元素、关系、标签、元数据、多视图、时序、CLI 校验和单页构建。自带 [DSL Skill](https://github.com/likec4/likec4/blob/main/skills/likec4-dsl/SKILL.md) | 主选。能直接表达决策、记忆、技能、字段和通信，可从单节点进入子图。额外成本是构建环境及领域约定的维护 |
| [Archloom](https://github.com/chtah/archloom) · [MIT](https://github.com/chtah/archloom/blob/main/LICENSE) | 与目标产品形态最接近。编码 Agent 读仓、维护 JSON、生成离线画布和 SVG，已有 [Skill](https://github.com/chtah/archloom/blob/main/skills/archloom/SKILL.md) 和测例 | 借鉴一份受版本管理的模型、稳定 ID 和代码变更后的增量维护。[公开字段契约](https://github.com/chtah/archloom/blob/main/skills/archloom/references/graph.md)约束节点和边、拒绝未知字段。要把作用域、证据和变换作为可查询信息需要额外约定。通用项目导览可优先选它 |
| [Agentic Diagrams Skill](https://github.com/agenticdiagrams/skills) 与 [Schema](https://github.com/agenticdiagrams/schema) · MIT | 现成的 Agentic YAML 编写和校验流程，原生表达 agent、skill、memory、prompt、model、场景片段。[规范](https://agenticdiagrams.com/docs/spec/)可独立采用 | 上一版已验证 YAML 结构。当前公开的 Skill 指向网页导入展示。本轮未核实同等开源、可离线部署的官方完整交互编辑器。保留为用户明确要求时的交换格式，避免维护两份事实模型 |
| [System Atlas](https://github.com/inkboard/system-atlas) · [MIT](https://github.com/inkboard/system-atlas/blob/main/LICENSE) | 单页等距地图、按章节揭示、下钻、沿消息路径看示例以及公开问题列表 | 借鉴分层阅读和问题追踪。等距场景与移动数据包需要更多视觉约定。只读源码时容易让读者把示意当观测。本轮不引入第二套 renderer |
| [Oracle Open Agent Spec](https://github.com/oracle/agent-spec) · Apache-2.0 或 UPL | 可以表达可构建流程，[控制流与数据流](https://oracle.github.io/agent-spec/development/howtoguides/howto_flowbuilder.html)有独立定义 | 借鉴控制与数据语义。反向分析遇到未解析对象、缺失实现和互斥路径时，保留证据比输出能运行的配置更重要 |
| [Mermaid](https://mermaid.js.org/syntax/flowchart.html)、[Cytoscape.js](https://js.cytoscape.org/)、[React Flow](https://github.com/xyflow/xyflow) | 前者适合嵌入文档，后两者提供图可视化或节点画布基础能力 | 如果只交付 README 可选 Mermaid。后两者需要自建模型浏览、证据面板和视图切换。已有完整应用可用，首版不引入 |

成熟度依据是维护状态、上游公开协议、可用工具链和本次实际验证。对 LikeC4 做了端到端试验。Archloom、System Atlas 和其他对照主要查看源码、示例、许可及公开说明，没有把它们全部安装后跑性能对比。以上项目的开放许可只覆盖各自明确发布的内容。

## 2. 为什么沿用 Skill 标准

[Agent Skills 规范](https://agentskills.io/specification)只要求带名称和描述的 `SKILL.md`，可携带参考材料、模板和脚本。[编写建议](https://agentskills.io/skill-creation/best-practices)强调按需加载。[Codex](https://developers.openai.com/codex/skills/) 和 [Claude Code](https://code.claude.com/docs/en/skills) 都有相应的技能机制。宿主能力和安装位置有差异，核心设计只依赖文件读取、搜索、写文件以及可选的本地构建命令。

已存在的 LikeC4 DSL Skill 善于回答语法问题，但它不决定“模型是否真的看到了这项技能”。我们的 Skill 只增加这类语义取证要求和交付标准。上游手册不整份打包进上下文。主流程即使没有安装其他 Skill 也可运行。无需额外部署 Agents SDK、MCP Server、模型 API 或数据库。

## 3. 为什么选 LikeC4 原生 DSL

| 需求 | 上游实现 | 需要补充的 Agent 约定 |
|---|---|---|
| 组合多种架构 | [自定义元素、关系与样式](https://likec4.dev/dsl/specification/) | 使用固定基本类型。自定义架构模式写进描述，保留共同的节点和关系身份 |
| 同一节点出现在多张图 | [模型与视图](https://likec4.dev/dsl/views/) | 每张图回答一个问题，同一角色、状态和模型调用共用 ID |
| 来源与条件 | [关系属性和元数据](https://likec4.dev/dsl/relationships/) | source、guard、payload、via、operation、rid 及未决状态 |
| 分支与并发 | [场景与序列](https://likec4.dev/dsl/views/dynamic/) | 用 alt、loop、parallel 表达可能路径，记录异常与提前返回。避免直接嵌套 parallel，复杂子流程下钻 |
| 入口和单页 | [项目配置](https://likec4.dev/config/)与[单文件发布](https://likec4.dev/guides/publish/) | 静态 JSON 配置直达总览，打包后检查外置资源，限制单页外连 |
| 未来定制交互 | [嵌入方式](https://likec4.dev/tooling/embed/) 与 [React 组件](https://likec4.dev/tooling/react/) | 仅当跨视图保持选择、同步字段差异或嵌入其他产品成为硬需求时增加外壳 |

[CLI](https://likec4.dev/tooling/cli/)可以验证语法、引用和布局。它无法替我们判断证据是否可信，也不强制任意 metadata 字段的业务语义。稳定性来自固定词表、样例回归与对关键路径的源码核实。这个边界比引入第二套语法或对所有编程语言做兼容更可控。

## 4. 本地验证记录

标的固定在 RedRSI-Serve `eb234efd27864f8658d367b31259852d7ae29716`。使用宿主 Agent 读源，独立目录准备 Node 24.22.3、LikeC4 1.61.1。没有启动标的服务、使用独立模型调用或接入生产数据。

- [模型](../examples/redrsi-map/agent-map.c4)通过 `likec4 validate --max-warnings 0 .`，运行 `likec4 build --output-single-file -o ./site .` 完成布局和网页生成。上游的 Skill 参考资料与实装 CLI 有差异。此版本将 `notes` 作为裸标识符、将 metadata 直接放入普通视图时均报错。采用 `taskNotes`，将项目元数据放在入口节点。
- 首次构建默认显示视图卡片和 default 标题。增加 [JSON 配置](../examples/redrsi-map/likec4.config.json)后页面直接显示总览。验证了调度器 → 通信 → 回执场景、模型客户端 → 上下文、嵌套工作流 → 能力。单击节点后从 Navigate to view 进入。Open details 可以显示嵌套工作流的源码路径和行号。
- 在场景页实际切换到 Sequence 后显示了预检拒绝与正常评测的互斥框。Diagram 模式可按图看步骤，不能把连续序号误读成所有分支都发生。
- 单文件构建内含脚本和样式，仍发现 CDN 字体引用和外置 favicon。发布版移除了默认外置图标请求入口，增加静态资源限制，保留系统字体回退。通过只绑定本机回环地址的 HTTP 预览复测发布版的总览和上下文下钻。内置浏览器限制直接访问 file 协议，本次未实测双击本地文件的表现。该产物适合本地阅读，外部分发前应重新检查脱敏、依赖和许可。
- 尚未用第二种宿主独立执行该 Skill，也未做多仓准确性、大图性能或真实轨迹测试。当前演示验证了模型表达与渲染可行性，无法证明任意项目的分析完整性。
