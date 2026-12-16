# Agent 角色、上下文与轨迹展示调研

2026-12-16 · [决策与实现方案](agent-atlas-v2.md) · [本地交互设计样例](../examples/agent-atlas/index.html)

## 选型标准

用同一组问题检验候选。角色总览能否保持预先校准的构图？同一角色多次请求能否复用身份？能否按原始消息顺序呈现输入并追溯变换？是否区分潜在路径和真实样本？可否本地单页交付？一个工具不必包办所有问题。

## 架构图如何分类

| 一手资料 | 借鉴 | 对模板库的约束 |
|---|---|---|
| [Microsoft Azure Architecture Center · Agent orchestration](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns) | 串行、并发、群聊、交接与动态编排 | 不把并行执行画成前后依赖。动态团队需要记录计划和重规划的决定方 |
| [Anthropic · Building effective agents](https://www.anthropic.com/research/building-effective-agents) | 路由、并行、编排者与执行者、评估与优化 | 工作流阶段不自动成为 Agent。一个模型角色自我迭代使用自环 |
| [OpenAI Agents SDK · Agents](https://openai.github.io/openai-agents-python/agents/) 和 [Handoffs](https://openai.github.io/openai-agents-python/handoffs/) | 管理者调用子 Agent 与交接后接管对话有不同语义。交接可过滤输入 | 先判断最终答复权，再决定箭头。交接的附件和历史分别记录 |
| [LangChain · Multi-agent](https://docs.langchain.com/oss/python/langchain/multi-agent) | 子代理、交接、技能、路由及上下文定制 | 技能可以改变同一个角色的可见能力。不能仅凭多个技能就多画几个 Agent |
| [Han 等 · Blackboard Architecture](https://arxiv.org/abs/2507.01701) | 共享介质与角色选择可以独立于点对点通信 | 画共享区，保留读写与过滤关系。论文里的具体策略不直接套给 RedRSI |

不同资料会把流程、角色拓扑、协调策略混在一个清单里。这里选择可组合的 **角色结构、通信方式、控制策略** 三个维度。比如 RedRSI 有共享黑板和团队调配，也有单个角色自己的调查循环，三者可以同时成立。群聊与黑板可能拓扑相同，介质上应分别写「消息按发言追加」和「任务状态可更新」。展示层从模板中挑选构图，事实层不强迫项目唯一归类。

## 可复用组件与验证深度

| 上游 | 能直接复用什么 | 还缺什么 | 决策 |
|---|---|---|---|
| [LikeC4 React](https://likec4.dev/tooling/react/) · [UI customization](https://likec4.dev/tooling/customization/) · [项目](https://github.com/likec4/likec4) | React 图组件支持 onNodeClick、onEdgeClick 和受控导航。ElementShape 插槽能替换图形 | 官方明确注明 UI 自定义仍属实验性。节点插槽不包含请求、分区差分、工具返回或上下文取证语义 | 不 fork。保留现有项目的技术图入口。后续如需嵌入，在图外共享选择状态，避免把整个详情页塞进节点。锁版本后做兼容测试 |
| [React Flow 自定义节点](https://reactflow.dev/learn/customization/custom-nodes) | 适合自定义交互节点、编辑与连线 | 精校模板首版并不要求拖拽编辑。额外引入状态、版式维护成本 | 未来需要团队编辑或自由布局时再引入 |
| [Mermaid Sequence](https://mermaid.js.org/syntax/sequenceDiagram.html) | 参与者、序号、loop、alt、par，适合 Markdown 和简单时序导出 | 与自有角色和请求索引同步、按样本叠加热度需要额外绑定 | 保留作轻量导出。当前样例用 HTML 与内联 SVG 对照具体交互 |
| [D3 Partition](https://d3js.org/d3-hierarchy/partition) 与 [Treemap](https://d3js.org/d3-hierarchy/treemap) | 按权重分区、矩形面积表达组成 | 面积需要已知且可相加的数值。按面积重排会破坏消息顺序 | 静态模式用 CSS 有序分区。完整计数到位时用按输入顺序的 Partition 或线性刻度。Treemap 仅用于分类汇总 |
| [Context Lens](https://github.com/larsderidder/context-lens) · MIT | 请求捕获、分类占比、上下文随轮次变化 | 依赖真实请求，需要本地代理。面向已有运行的请求构成 | 借鉴类别和轮次切换，静态 Skill 不引入代理 |
| [Context Viewer](https://github.com/nilenso/context-viewer) · MIT | 以对话日志、转录或长提示为输入进行组件级拆分 | 不会仅凭角色定义恢复运行时数据值 | 作为有授权的离线日志对照工具，不添加服务依赖 |
| [Langfuse Agent Graphs](https://langfuse.com/docs/observability/features/agent-graphs) | 聚合视图和逐次执行视图区分循环、重复调用 | 聚合节点不代表某一轮实际发出的消息 | 复用交互原则。将潜在、单次、统计三个数据层显式分开 |
| [OTel GenAI 推理约定](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/client-inference.md) | 提供请求级输入输出 token 属性与可选消息字段 | 供应商用量无法精确分摊到检索片段，也没有保证跨层的字段对应 | 未来首选导入来源，固定版本并映射到规范化事件。按需补范围和事件关联键 |
| [tiktoken](https://github.com/openai/tiktoken) · [js-tiktoken](https://www.npmjs.com/package/js-tiktoken) | 在指定编码上对给定文本计数 | 编码、动态值或消息包装不同会改变数量 | 本次以 js-tiktoken 1.0.21 的 o200k_base 离线计算固定 system 文本。计数直接写入展示样例，页面本身不下载词表 |

## 为何改变上一版的建议

上一版假定分析结论主要是一张图，LikeC4 原生 DSL 成本最低。现在基本分析单位是「角色在某一步发给模型的请求」。它包含有序的消息和片段，以及阶段间的字段映射。把它们全变成图节点会掩盖角色，把结构硬塞进字符串元数据又难校验。新版建议用一个版本化 JSON 文档承载这些事实，角色图是其投影。原有 C4 可作为可选技术视图，避免让用户同时维护两套事实。

## 验证边界

- 上一版已用 LikeC4 1.61.1 验证原生模型、交互和单文件构建。本轮对 React 与 UI 扩展查阅官方接口，未将扩展编译进旧版产物。
- 新版实物为独立本地交互设计样例。浏览器检查包括角色切换、模板、知识与工具、跨角色信息、五条分支、时序缩放和折叠、十二种教学构图切换。演示数据固定在页面内。它还不是可读取任意仓库 JSON 的通用渲染软件。
- 源码基线为 RedRSI-Serve 的 eb234efd27864f8658d367b31259852d7ae29716。未启动标的引擎。当前目录没有 runs 记录。其余候选以公开文档、源码说明和接口为依据，未宣称做过全面安装、吞吐对比或跨框架准确率测试。
