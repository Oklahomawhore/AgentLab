# 开源调研与选型依据

调研日期 2026-12-16。目标是从已有仓库恢复 Agent 的构成、控制权、消息通道和上下文变化。首个样本为自研 Python 编排器 RedRSI-Serve。判断开源可复用程度时，优先检查许可证原文、公开接口、源代码、发行记录和能否脱离目标程序运行。以下版本仅标明本次核查或试用的快照，不承诺都是最新稳定版。

## 1. 实际验证改变了什么

**如果只接框架解析器，恰好会错过目标系统。** 如果只接通用调用图，可以恢复复杂回调，却仍会在队列处断开。最有价值的自研工作是把角色配置、分支、状态对象和消息包装关联到调用点。

样本为 `eb234efd27864f8658d367b31259852d7ae29716`。在 Windows、Python 3.12 下只解析 Python 文件，未导入目标模块、启动服务或调用模型。结果仅针对下列入口和模式，不能外推为工具在其他仓库的精度。

| 探针 | 本次看到的输出 | 对架构的影响 |
|---|---|---|
| [Agent-Wiz OpenAI mapper](https://github.com/Repello-AI/Agent-Wiz/blob/master/src/repello_agent_wiz/frameworks/openai_agents/mapper.py) | 人工对照 `assistant = Agent(name="demo", instructions="Help")` 返回 `demo`。扫描 `redrsi_serve/` 的 Agent 注册结果为空，未报告跳过文件 | 框架识别为空应触发自研编排规则，不能推断项目无 Agent |
| [LibCST 1.8.6](https://libcst.readthedocs.io/en/latest/metadata.html) | 解析目标包。`run.py:149` 的限定名指向 `scheduler_and_agents.CentralGPUScheduler`，`nested_workflow.py:955` 为函数内 `self.scheduler.submit` | 适合准确取位置、词法作用域和导入线索。跨文件重导出、实例类型交给调用图 |
| [PyCG 1.0.0](https://pypi.org/project/pycg/1.0.0/) | `run.py:149` 定位到 `orchestration.scheduler` 的构造器。`team.py:324` 同时返回嵌套和直接两个 Runner。`investigator.py:402` 找到嵌套的 `_inv_step_runner` | 保留候选集合，再用 `spec.mode` 和参数绑定收窄。复用回调与重导出解析能力 |
| 同一 PyCG 输出 | `scheduler.py:398` 解析到 `Future.set_result`。`:621` 和 `:350` 分别识别 `PriorityQueue.put/get`，`:780` 则是 `unresolved = outside value` | 把 `req/fut → _QueuedItem → _ready_q → item.fut` 单独建模。后者属于规则推导，保留工具原始未知状态 |
| [NetworkX](https://networkx.org/documentation/stable/reference/classes/multidigraph.html) 与 [Agentic YAML](https://github.com/agenticdiagrams/schema) | 在手工标注的节选上验证两条分支路径及视图结构。详细检查见仓库入口 | 能把分析和展示分开开发。结构有效不等于语义正确 |

### 复核方式

在隔离环境中准备 `pycg==1.0.0`、`libcst==1.8.6` 和 `pydantic==2.12.5`。下列命令在标的仓库根目录执行，输出路径指向分析端工作目录。只将使用者选定的源码目录作为输入。

```sh
python -I -m pycg --package . redrsi_serve/run.py --cap 100 -o ../calls.json
python -I -m pycg --package . redrsi_serve/run.py -o ../calls-default.json
```

在 `calls` 中按调用者全名和 `line` 检查 `callees`、`unresolved`。两种配置下，Runner 分派、调查回调和 GPU 消费端未决点的结果一致。`--cap` 是抽象值集合的上限。该对照只能排除本次设置导致这几个差异的解释。LibCST 使用 `MetadataWrapper`、`PositionProvider`、`QualifiedNameProvider`。Agent-Wiz 取上述 mapper 的 Git blob `c180bb2a434555377efe320459e335e9767130c9`，依次调用 `gather_tool_definitions(path)`、`gather_agent_definitions(path, tools)`，只对比返回字典的键。未运行其其他框架、完整 CLI 或报告模型。对照文件顶端另有 `from agents import Agent, Runner`，只作语法输入。没有把标的代码发送到这些项目的在线服务。

## 2. 哪些现成产品接近目标

| 候选和开放范围 | 可直接借用 | 对 RedRSI 的缺口与决策 |
|---|---|---|
| [Agentic Radar](https://github.com/splx-ai/agentic-radar) · [Apache-2.0](https://github.com/splx-ai/agentic-radar/blob/main/LICENSE) | 框架 AST 扫描器、报告结构。[版本声明](https://github.com/splx-ai/agentic-radar/blob/main/pyproject.toml) 0.14.2 标为 Alpha，有[发行记录](https://github.com/splx-ai/agentic-radar/releases) | [OpenAI 解析器](https://github.com/splx-ai/agentic-radar/blob/main/agentic_radar/analysis/openai_agents/parsing/agents.py) 以 Agent 和 handoff 调用赋值为入口。正式接入标准框架时优先评估 scan 结果适配。仅源码审阅，不启用其运行测试 |
| [Agent-Wiz](https://github.com/Repello-AI/Agent-Wiz) · [Apache-2.0](https://github.com/Repello-AI/Agent-Wiz/blob/master/LICENSE) | [项目声明](https://github.com/Repello-AI/Agent-Wiz/blob/master/pyproject.toml) 0.6.0。extract 生成图 JSON，可对照标准框架的 Agent、工具、交接 | 局部实测如上。作为基准和可选输入，用原有解析结果补充事实。不同扫描器命中同一构造点要去重 |
| [CodeBoarding](https://github.com/CodeBoarding/CodeBoarding) · [MIT](https://github.com/CodeBoarding/CodeBoarding/blob/main/LICENSE) | 开放分析引擎与 CLI。通用静态分析结合模型做组件划分、命名和描述，已有 [analysis.json 实例](https://github.com/CodeBoarding/CodeBoarding/blob/58291a48b2a609f68e0d19dccd0f3a605907ed28/.codeboarding/analysis.json) | 对照“系统总览”是否易读，可后接组件层。模块聚类无法独立回答“同一类的哪个角色看到了哪个键”。首版避免引入第二条模型调用链 |
| [Lattice](https://github.com/DahunHan/lattice) · MIT | 项目文件发现、角色分组、无需模型的模式扫描。[清单](https://github.com/DahunHan/lattice/blob/main/package.json) 0.3.2 | README 说明主要依赖正则。适合作为项目发现参考，不用它证明分支条件、别名和跨函数字段传递 |
| [AgentProof](https://github.com/NordicAgents/AgentProof) · MIT | 已建模图上的可达性、死端与时序属性检查，[论文](https://arxiv.org/abs/2603.20356)提供方法背景 | 部分框架提取使用原生工作流对象。首版不加载目标应用。后续仅投影控制流子图，先保留条件和未决转移，才考虑形式验证 |
| [ContextIQ](https://contextiq.trango-compute.com/agent-workflow-visualizer) 与 [OpenAI draw_graph](https://openai.github.io/openai-agents-python/visualization/) | 前者参考源码定位交互，后者可画 SDK Agent 对象的工具和交接 | 本次未核实 ContextIQ 解析器的开源许可。draw_graph 需要已构建的对象。均不承担无执行的仓库分析 |
| [AgentFlow 论文](https://arxiv.org/html/2607.01640v1) | Agent Dependency Graph 把模型、提示、能力、状态、控制策略及不同依赖分开，和本项目最相关 | 其评估重点是框架程序。借用类型化建模和规则注册的做法，额外处理非框架 Python。未核实可直接分发的对应实现与许可证，不把论文当软件依赖 |

**成熟度判断**。真正可直接纳入主链的是解析、图算法、数据校验和出图组件。Agent 专用扫描器有价值，但各自的框架假设必须单独验证。产品是否开源、格式是否开放、托管网页能否复用是三个独立问题。以上只在明确的开源范围内复用。

## 3. 逐层技术选择

| 层 | 主选与理由 | 其他方案与切换条件 |
|---|---|---|
| 源码与定位 | Python [ast](https://docs.python.org/3/library/ast.html) 读取常量形态和表达式，配合 [LibCST 元数据](https://libcst.readthedocs.io/en/latest/metadata.html)。其[许可文件](https://github.com/Instagram/LibCST/blob/main/LICENSE)同时列出 MIT 与部分 PSF 衍生文件 | 仅对候选文件加载 LibCST，避免双份全仓树常驻内存。新增 TS/JS 时接 [Tree-sitter](https://github.com/tree-sitter/tree-sitter) 和对应语言语义服务，不假设语法树能给出真实调用目标 |
| 跨文件调用 | [PyCG](https://github.com/vitsalis/PyCG/releases) Apache-2.0，CLI 独立进程，先固定实测 Python 版。按格式版本读 JSON，失败保留局部规则结果 | 同名项目有 Rust 2.x 和 Python 1.0.0，不能混用实测结论。以样例回归后再切换。[Pyright](https://github.com/microsoft/pyright) 可用于类型疑难点，[Grimp](https://github.com/python-grimp/grimp) 的导入图可做包依赖视图 |
| 领域关系与契约 | [NetworkX MultiDiGraph](https://networkx.org/documentation/stable/reference/classes/multidigraph.html) 支持多重边，[BSD-3-Clause](https://github.com/networkx/networkx/blob/main/LICENSE.txt)。[Pydantic](https://docs.pydantic.dev/latest/concepts/json_schema/) 的模型输出 JSON Schema，[MIT](https://github.com/pydantic/pydantic/blob/main/LICENSE) | 先使用内存图、JSON 和本地内容缓存。跨版本跨仓查询变成瓶颈后再测图数据库。当前契约手写，实施时用单一模型生成并做兼容测试 |
| 语义补全 | [OpenAI Agents SDK Python](https://github.com/openai/openai-agents-python) · [MIT](https://github.com/openai/openai-agents-python/blob/main/LICENSE)。可限制工具、轮次与结构化输出。只由分析器调用 | 单一角色先实现，静态模式完全离线。若所有未决项都能用规则闭合，跳过模型 |
| 图示与运行时 | 展示选 Agentic YAML + [Mermaid CLI](https://github.com/mermaid-js/mermaid-cli)，后续运行时选 [OTel GenAI](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-agent-spans.md) 接入 | [OpenInference](https://github.com/Arize-ai/openinference) 可补足多框架埋点。[Langfuse 聚合和展开](https://langfuse.com/changelog/2026-07-13-graph-view-modes)作为交互参考。动态阶段再决定后端 |

## 4. 展示 DSL 有三个现实选择

1. **采用 [Agentic YAML 0.1](https://agenticdiagrams.com/docs/spec/)**。节点有稳定键，边用 `from/to`，条件、场景与布局可以独立表达。[Schema 包](https://github.com/agenticdiagrams/schema)标明 MIT。已把原始 [JSON Schema](https://github.com/agenticdiagrams/schema/blob/main/schema/agentic.v0.1.json) 和许可放在 `vendor/agenticdiagrams/`，上游 Git blob 为 `e5d1cfd6658986b94f8394fed6a1bfada91a2899`，读取时包清单为 0.1.9。根和边限制附加属性，节点 metadata 仅允许标量，边 metadata 偏展示提示。用短 ID 关联分析结果，保留独立事实文件。未假定编辑器开源或往返保存一定保留扩展字段。
2. **兼容候选 [Oracle Open Agent Spec](https://github.com/oracle/agent-spec)**。Apache-2.0 或 UPL-1.0 可选。其 [Flow Builder](https://oracle.github.io/agent-spec/development/howtoguides/howto_flowbuilder.html) 把控制连接和数据连接分开，适合已确定定义、需要跨运行时迁移的流程。反向分析时缺失实现、分支和对象很常见，先不把推断路径转成可执行规格。
3. **架构文档候选 [LikeC4](https://github.com/likec4/likec4)**。[MIT](https://github.com/likec4/likec4/blob/main/LICENSE)，适合层级与多视图。若用户更关心跨服务依赖，可以增加导出器。首版直接生成 Mermaid 文档最省交付成本。阅读型本地交互需要筛选、邻域和路径高亮时优先 [Cytoscape.js](https://js.cytoscape.org/)。需要可编辑画布时再选 [React Flow](https://github.com/xyflow/xyflow) 与独立布局算法。

## 5. 复用边界

把外部解析器做成可替换的输入适配器，记录工具版本、输入范围、失败文件、未决点和原始证据。禁止静默合并不同工具的冲突。发布前再核查具体锁定依赖、传递许可证与 NOTICE。调研中未运行的候选仅代表文档或源码审阅，不代表做过性能、精度、厂商服务或全框架兼容测试。
