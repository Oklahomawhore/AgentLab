# Agent Atlas 2 制作约定

模型数据采用 UTF-8 JSON，见 [JSON Schema](../assets/atlas.schema.json)。主页面加载 [viewer.html](../assets/viewer.html) 中同一套渲染代码。所有来源由宿主读取并以纯文本写进 JSON，发布脚本不会遍历目标仓库。用户可以在浏览器选取另一个模型，无需本地服务。

## 最小可运行模型

以下是语法示例。实际交付替换成有依据的内容。没有证据时省略可选能力。

```json
{
  "schemaVersion":"agent-atlas/2",
  "project":{"name":"example","revision":"working-tree","scope":"单任务示例","analyzedAt":"unknown","skillVersion":"0.4.0"},
  "roles":[{"id":"review","name":"审阅者","mission":"根据材料指出问题"}],
  "steps":[{"id":"review_call","label":"审阅","action":"读入材料并返回结论"}],
  "scenarios":[{"id":"main","label":"普通路径","steps":["review_call"]}],
  "requests":[{"step":"review_call","systemKind":"template","system":"你是审阅者。","user":"{{material}}","segments":[{"key":"material","title":"材料","kind":"data","raw":"{{material}}"}]}],
  "sources":{}
}
```

## 取证和建模

- `project` 保存项目、revision、范围、分析时间、Skill 版本。`roles` 每种实际决策角色一项。保留逻辑 ID、原始 agentId、中文名、mission 和来源。`steps` 是逻辑阶段，`scenarios` 只引用步骤。用 `roles` 限制适用范围，`focus` 指定默认展开步骤，且每个角色至少需匹配一条轨迹。不同含义和消息布局使用不同 step ID，循环次数留给观测。
- `architecture.template` 可选 Single agent / ReAct、Pipeline、Router、Supervisor、Hierarchy、Fan-out / Fan-in、Handoff、Evaluator / Optimizer、Group Chat、Peer network、Debate / Judge、Blackboard。角色顺序必须对应图谱里的槽位。没有可靠匹配时用 links 和角色卡。有公共黑板时用 `architecture.shared`，只在有明确中心角色时指定 `hub`。图谱教学示例只用于解释模式。
- `shared.title` 为资源名称，`id` 保留实际类型名。用 `fields` 列出重要字段，每行写成 `["进行中的任务", "in_flight_claims", "Dict[str, ActiveClaim]"]`。没有类型或只能确认含义时，可用原有的两项形式 `["并行任务", "正在处理的范围"]`。整块黑板展示在全部角色上方，黑板不占 Agent 数量。
- 用 `shared.source` 指向类定义或初始化片段。`readLabel` 和 `writeLabel` 分别说明角色读到什么、写回什么，`readSource` 和 `writeSource` 指向对应依据。这三个来源字段使用 `sources` 里的 ID。字段存储、角色快照与模型请求可能不同，读写说明应以实际调用点为准。
- `sources` 是以稳定 ID 为键的字典。每项 `path` 必须为仓库相对路径，使用正斜杠。`line` 和可选 `column` 从 1 开始，`end` 为末行。`text` 保存经核实、允许展示的原文。仅有位置时省略 text。禁止相对上跳和把 URL、绝对路径或命令写进 path。
- 每个有模型调用的步骤给出 `requests[]`。可选 `role` 覆盖通用请求。`system` 支持字面替换 {role}、{agent_id} 和 {focus}。`systemSource`、`userSource` 引用真实定义位置。`user` 可保存完整模板。`segments` 按原始发送顺序排列，含 title、kind（常用 `data`、`memory`、`rule`、`input`）、summary、field、detail、source 或 raw。原始正文优先，额外证据用 extra。role 特有的差异可用 `overrides`。无独立请求的步骤不添加空请求。输入、输出和约束分开。真实多条消息以本地观察记录为准。
- `tools` 支持 name、label、原始 description、inputSchema、参数声明 source、模型可见的 instructions、实现 implementation。缺少标准 description 就引用原始说明和参数，不把自写概括冒充原文。`skills` 保存 name、status、source、activation，可选顶层 `skillNote` 说明当前入口的挂载策略。完整 SKILL.md 从首行 frontmatter 到末行，按纯文本读，不执行。需要按角色区分时添加 roles。
- `memory` 与条目取证见 [SOP](memory.md)。`transfers` 通过 from、to、via、title、detail 和 source 描述字段经由哪条通道传递。通用规则允许用 {role}、{peer} 指代来源和目标。
- `scenarios[].events` 可选。节点编号 0 至 3 依次表示交互、角色、执行机制和状态。每事件带 step、from、to、kind、label 及可选 condition、both。kind 取 control、data、memory 或 async。没有足够依据画泳道时只提供步骤，不杜撰事件。

## 从轨迹生成窗口

先按[上下文取证](context.md)调查，再填写数据。`agent-atlas/2` 增量扩展，不需要坐标、颜色或框架名。旧请求仍可读，不匹配的内容不会自动推断为丢弃。

- `requests[].coverage` 可选 `partial` 或 `complete`，分别表示只确认部分参数、确认发送结构完整。省略表示未声明。用 `steps[].action` 注明不可见的部分。`systemKind` 可选 `template`、`summary`、`unknown`。只有 template 把 system 本身当模板原文，其他情况回看 systemSource。顶层 system 排在最前，其他输入依次取 segments。若只掌握整体 user 模板，保留 user 并将 segments 留空。
- `segments[].key` 在请求内部唯一，沿用原语义标识，保留字 `system` 代表顶部指令。`kind` 推荐 system、input、data、history、retrieval、memory、tool、summary、rule。未知类型用数据色。`condition` 标注注入条件。`tokens` 仅填有计数依据的非负整数，模板计数应注明编码和计数范围。动态内容留空，不能按字数伪造。标题、条件、原文和计数可按角色 overrides，标识不变。
- 默认比较当前场景上一个有请求的步骤，跳过工具执行等普通动作。可指定 `baseStep` 为此路径较早的一个请求步骤 ID，或设为 null 开启独立分支。不同上游无法共用同一组变化时拆分步骤。跨角色即使 key 相同也不能自动认定传递。
- `contextChanges[]` 每项必填 `op/title/detail/source`。操作为 keep（有证据的原样传递）、derive（重组）、filter（筛选）、truncate（截断）、compress（摘要压缩）或 drop（不再整段发送）。`source` 指向变换发生处。`from` 可选，填写比较基准中有证据的分区 key 数组。独立外部数据不要强配前一帧。`to` 可选，引用本次分区，drop 不填。`phase` 默认 input，output 仅解释本次请求后的处理，不把未生成的结果提前放入窗口。描述须区分代码条件和实测结果。

例如，前一步有 `notes` 分区，源码 `makeBrief` 确认将其压缩后在下一次请求中发送。下一次请求可这样写。

```json
{
  "step": "verify",
  "segments": [{"key":"brief","kind":"summary","title":"检查摘要","field":"note","source":"sendNote"}],
  "contextChanges": [
    {"op":"compress","title":"笔记压缩","from":["notes"],"to":"brief","source":"makeBrief","detail":"只发送由笔记生成的摘要，笔记仍保存在外部状态。"}
  ]
}
```

`sources` 里的表达式可以解释输入的组装方式，永远不能代替实测值。原文缺失时仅展示已有描述和位置。单页不需要运行被分析工程。

## 本机构建与验收

在独立目录保存模型。把下面的 SKILL_DIR 换为实际技能目录。使用 Python 3.10 或更高版本。

```sh
python SKILL_DIR/scripts/build.py agent-atlas.json -o index.html
```

可选安装 jsonschema 后加 `--check-schema`。打包脚本默认执行引用、ID、路径与必填结构校验；若当前环境无法使用 Python，打开 viewer.html 并选择「导入数据 → 打开架构模型 JSON」。浏览器读取的单文件上限为 16 MiB。

交付时逐层核实一个角色和一份请求模板。有真实请求时再对照原始记录。确认切换角色后原文与权限正确，源码能跳到本地副本，用户可清除导入。模型和单页都含内嵌正文。若对外分享，另建移除私密原文的版本重新构建，避免仅在 UI 中折叠。

## 运行数据输入

用户手动绑定当前步骤时，选择一个含 messages 的 JSON 对象或消息数组。任意 system、developer、assistant、tool、user 消息及结构化内容按顺序显示。可包含 tools 和 usage。此操作追加到选中步骤。批量导入使用以下结构，替换此前的请求集合。角色、路径、步骤和 revision 必须与模型一致。

```json
{"revision":"working-tree","runs":[{"id":"example-run","roleId":"review","scenarioId":"main","complete":true,"requests":[{"stepId":"review_call","messages":[{"role":"user","content":"示范输入"}]}]}]}
```

ID 代表一条样本，按请求出现顺序区分同一步的多次尝试。只有显式 complete 为 true 的样本才纳入该角色的路径占比。分母为所导入、同角色的完整样本数。时序图始终标注源码推演。不能拿路径命中次数当作每条边的实测热度。

### 按运行样本比较

同一 run 的 `requests` 按发送顺序排列，允许对同一步多次请求。跨角色轨迹按步骤 actor 归属，若请求带 `roleId` 则应与 actor 相同。run.roleId 是样本入口，用于统计路径。每个请求可给唯一 `id` 和 `previousId`，后者只能指向本次 run 中更早的请求。省略默认用上一条记录，null 用于独立分支或缺帧后重新开始。禁止把并行兄弟请求当作因果链。手动单次绑定不自动连接。

消息可带稳定 `contextKey`、`kind` 和 `tokens`。附带工具定义时保留键 tools。没有键时仅对同角色完全一致的消息内容做逐条匹配。请求总量来自 `usage.input_tokens` 或 `usage.prompt_tokens`。仅在各分区均有计数时绘制按比例的色带，分区框只表示输入顺序。实测请求也可带 `contextChanges`，仅记录本次有证据的操作，source 可省略。from / to 引用消息 contextKey。不能把源码规则自动带入实测。

例如，下面是同一次运行里某次重试的请求片段。前一请求 r1 包含键为 matches 的工具消息。

```json
{"id":"r2","stepId":"review_call","previousId":"r1","messages":[{"role":"user","content":"书名","contextKey":"title","kind":"retrieval"}],"contextChanges":[{"op":"filter","from":["matches"],"to":"title","title":"只传书名","detail":"样本记录了字段选择操作。"}]}
```

## 三维架构和多项目比较

- `roles` 每项可设置 `icon`，支持 hub、search、check、write、code、chart、layers、cloud 和 agent。`conditional: true` 表示条件角色，在职责里写清触发条件。模型、解析器和工具仅作为能力或步骤。
- `architecture.links` 的方向是事实依据。写明 `from`、`to` 和 `label`，可用 `kind` 指定 control、data、memory、async 或 conditional。双向同义连接可设 `both: true`，委派与回传字段不同则分成两条。共享黑板使用 `shared`，不据此补全代理之间的直连。未提供 links 时，只有已匹配的教学模板才补充对应槽位的连线。
- 需要让轨迹联动角色时，所有 `steps[].actor` 填写角色 ID，每个角色至少出现一次。不在这些场景中另设 `scenarios[].roles`。`requests[].role` 和步骤角色保持一致。旧版同一轨迹套多个角色时不填 actor。
- 公开仓库可填写 `project.github`（owner/repo）和 40 位十六进制 `revision` 生成固定行号链接。`stars` 与 `asOf` 仅用于注明仓库快照。源码引用仍为相对路径。打开外部链接前网页不访问网络。
- 命令 `python scripts/build.py a.json --compare b.json c.json -o index.html` 合并若干独立模型。用短且唯一的 `project.slug` 作为 URL 片段，用 `project.stack` 说明入口。每个模型单独检查。禁止凭并列展示而虚构跨项目关系。
