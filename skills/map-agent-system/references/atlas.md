# Agent Atlas 2 制作约定

模型数据采用 UTF-8 JSON，见 [JSON Schema](../assets/atlas.schema.json)。主页面加载 [viewer.html](../assets/viewer.html) 中同一套渲染代码。所有来源由宿主读取并以纯文本写进 JSON，发布脚本不会遍历目标仓库。用户可以在浏览器选取另一个模型，无需本地服务。

## 最小可运行模型

以下是语法示例。实际交付替换成有依据的内容。没有证据时省略可选能力。

```json
{
  "schemaVersion":"agent-atlas/2",
  "project":{"name":"example","revision":"working-tree","scope":"单任务示例","analyzedAt":"unknown","skillVersion":"0.2.0"},
  "roles":[{"id":"review","name":"审阅者","mission":"根据材料指出问题"}],
  "steps":[{"id":"review_call","label":"审阅","action":"读入材料并返回结论"}],
  "scenarios":[{"id":"main","label":"普通路径","steps":["review_call"]}],
  "requests":[{"step":"review_call","system":"你是审阅者。","user":"{{material}}","segments":[{"title":"材料","kind":"data","raw":"{{material}}"}]}],
  "sources":{}
}
```

## 取证和建模

- `project` 保存项目、revision、范围、分析时间、Skill 版本。`roles` 每种实际决策角色一项。保留逻辑 ID、原始 agentId、中文名、mission 和来源。`steps` 是逻辑阶段，`scenarios` 只引用步骤。用 `roles` 限制适用范围，`focus` 指定默认展开步骤。不同含义和消息布局使用不同 step ID，循环次数留给观测。
- `architecture.template` 可选 Single agent / ReAct、Pipeline、Router、Supervisor、Hierarchy、Fan-out / Fan-in、Handoff、Evaluator / Optimizer、Group Chat、Peer network、Debate / Judge、Blackboard。角色顺序必须对应图谱里的槽位。没有可靠匹配时用 links 和角色卡。有中心角色及公共黑板时配置 hub 与 shared.fields，每行是中文标签和说明。图谱教学示例只用于解释模式。
- `sources` 是以稳定 ID 为键的字典。每项 `path` 必须为仓库相对路径，使用正斜杠。`line` 和可选 `column` 从 1 开始，`end` 为末行。`text` 保存经核实、允许展示的原文。仅有位置时省略 text。禁止相对上跳和把 URL、绝对路径或命令写进 path。
- 每个有模型调用的步骤给出 `requests[]`。可选 `role` 覆盖通用请求。`system` 支持字面替换 {role}、{agent_id} 和 {focus}。`systemSource`、`userSource` 引用真实定义位置。`user` 可保存完整模板。`segments` 按原始发送顺序排列，含 title、summary、field、detail、source 或 raw。原始正文优先，额外证据用 extra。role 特有的差异可用 `overrides`。无独立请求的步骤不添加空请求。输入、输出和约束分开。真实多条消息以本地观察记录为准。
- `tools` 支持 name、label、原始 description、inputSchema、参数声明 source、模型可见的 instructions、实现 implementation。缺少标准 description 就引用原始说明和参数，不把自写概括冒充原文。`skills` 保存 name、status、source、activation。完整 SKILL.md 从首行 frontmatter 到末行，按纯文本读，不执行。需要按角色区分时添加 roles。
- `memory` 与条目取证见 [SOP](memory.md)。`transfers` 通过 from、to、via、title、detail 和 source 描述字段经由哪条通道传递。通用规则允许用 {role}、{peer} 指代来源和目标。
- `scenarios[].events` 可选。节点编号 0 至 3 依次表示交互、角色、执行机制和状态。每事件带 step、from、to、kind、label 及可选 condition、both。kind 取 control、data、memory 或 async。没有足够依据画泳道时只提供步骤，不杜撰事件。

## 本机构建与验收

在独立目录保存模型。把下面的 SKILL_DIR 换为实际技能目录。使用 Python 3.10 或更高版本。

```sh
python SKILL_DIR/scripts/build.py agent-atlas.json -o index.html
```

可选安装 jsonschema 后加 `--check-schema`。发布脚本只打包文档，浏览器加载时再检查引用、步骤和路径。若当前环境无法使用 Python，打开 viewer.html 并选择「导入数据 → 打开架构模型 JSON」。浏览器读取的单文件上限为 16 MiB。

交付时逐层核实一个角色和一个真实请求。确认切换角色后原文与权限正确，源码能跳到本地副本，用户可清除导入。模型和单页都含内嵌正文。若对外分享，另建移除私密原文的版本重新构建，避免仅在 UI 中折叠。

## 运行数据输入

用户手动绑定当前步骤时，选择一个含 messages 的 JSON 对象或消息数组。任意 system、developer、assistant、tool、user 消息及结构化内容按顺序显示。可包含 tools 和 usage。此操作追加到选中步骤。批量导入使用以下结构，替换此前的请求集合。角色、路径、步骤和 revision 必须与模型一致。

```json
{"revision":"working-tree","runs":[{"id":"example-run","roleId":"review","scenarioId":"main","complete":true,"requests":[{"stepId":"review_call","messages":[{"role":"user","content":"示范输入"}]}]}]}
```

ID 代表一条样本，按请求出现顺序区分同一步的多次尝试。只有显式 complete 为 true 的样本才纳入该角色的路径占比。分母为所导入、同角色的完整样本数。时序图始终标注源码推演。不能拿路径命中次数当作每条边的实测热度。
