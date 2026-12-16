# agent-map/1 · 在 LikeC4 中表达 Agent

只创建一份模型文件 `agent-map.c4`。以此 Skill 的 [agent-spec.c4](../assets/agent-spec.c4) 原样作为文件前缀，后接业务模型与视图。将 [likec4.config.json](../assets/likec4.config.json) 复制到输出目录，它只负责让站点打开时直达 `index`。渲染目录不引入标的提供的构建配置或插件。

## 模型

以有意义的小写开头标识符命名节点，保持跨次生成稳定，避免用 `notes` 等语法关键字。每个节点选择一种主类型。角色用 `agent`，动作步骤用 `stage`，模型边界用 `endpoint`，工具与技能分别用 `tool / skill`。拆开 `prompt` 指令和 `context` 消息内容。`memory` 表示工作或持久状态，`knowledge` 表示可检索来源，`channel` 表示队列等介质，`policy` 表示约束。其他概念使用 `component` 加 `metadata { subtype "…" }`。

边从动作发起者指向接收者，数据边从提供者指向读者。按启动、调用、委派、会话移交选择 `activates / calls / delegates / handsOff`，按异步投递与回执选择 `sends / replies`，按提供、写入、转换、约束选择 `supplies / writes / transforms / governs`。`related` 仅用于无法归类的弱关系，说明原因。MCP、A2A、队列等协议和介质记录在 `via`，避免为每种框架创造关系名。

每个节点和边先写一个状态标签，再写属性。

- `#declared` 仅有定义或注册。未找到接入路径时不要补调用边。
- `#possible` 入口和调用证据支持的条件路径。时间、频率、真实内容仍未知。
- `#inferred` 可解释但未被源码直接证实的归类，图上写“推断”，放到细节视图。
- `#unresolved` 缺少实现、运行条件或其他证据，标明需补什么，禁止伪造目标。

每个节点和关系的 `metadata.source` 填写仓库相对路径与包含首尾的行号，可用字符串数组附多个证据。入口节点另记 `profile`、`repository`、`revision`、`scope`、`omitted`。没有版本信息时如实注明。每条边给出稳定唯一 `rid`，在 `guard` 写条件或“无附加条件”，`payload` 写载荷名或控制意图。字段变化补 `operation`，常用 copy、window、filter、omit、summarize、serialize、reselect。多个变化串成中间 `context` 节点。需要表达特定消费者时补 `fieldIn / fieldOut / scope`。名称不能替代依据。

## 最小写法

以下是拼到词表后的虚构语法示范。交付时只保留目标代码能支撑的内容。

```likec4
model {
  runner = agent "负责决策的角色" {
    #possible
    metadata {
      source "example.py:5-12"
      profile "agent-map/1"
      repository "example"
      revision "working-tree"
      scope "example.py::run"
      omitted "外部工具实现"
    }
  }
  history = memory "会话历史" {
    #possible
    metadata { source "example.py:3-4" }
  }
  history -[supplies]-> runner "注入当前会话" {
    #possible
    metadata {
      rid "session_history"
      source "example.py:7-8"
      guard "会话存在"
      payload "messages"
      via "memory"
    }
  }
}
views {
  view index {
    title "决策所需的上下文"
    include runner, history
    autoLayout LeftRight
  }
}
```

## 一张网页的视图

首页 `view index` 保留关键角色、主要状态、决策、动作出口。按证据增加 `delivery` 通信、`inputs` 模型输入、`resources` 能力、`dynamic view attempt` 关键分支。对大仓库按任务或子系统加视图，复用节点 ID。用 `include scheduler with { navigateTo delivery }` 连接已定义的子图。用 `variant sequence` 和 `alt / when / else` 表达互斥分支，`parallel` 表达并发，`loop` 表达循环。仅在存在实际依据时连接相邻步骤。对只有声明的技能用灰色虚线边框，避免画虚构接入线。

## 校验与交付

本例验证基线是 LikeC4 1.61.1。优先调用已准备的固定版本 CLI。在只含本次模型和受信 JSON 配置的目录中执行，输出使用专用目录。

```sh
likec4 validate --max-warnings 0 .
likec4 build --output-single-file -o ./site .
```

若环境使用 npm 且允许获取工具，可以将命令中的 `likec4` 换成 `npm exec --yes --package=likec4@1.61.1 -- likec4`。模型为可信的本地生成物，不接受任意外部脚本、导入、图标 URL 或 HTML。首次安装可能需要网络。使用已有 CLI 或缓存时不必重新下载。

构建后核对 `site/index.html`。上游可能引用远程字体和外置图标。要求离线展示时，在发布副本首个脚本和样式之前，把默认 favicon 链接替换为下面的静态标记并复查页面，保留第三方许可。不要把模型正文插入页面脚本。若上游结构变化，先检查 head，不要盲目替换。该策略限制资源加载，不能代替审查外链、导出与分享操作。

```html
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline' 'wasm-unsafe-eval' blob:; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; worker-src blob:; connect-src 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"><link rel="icon" href="data:,">
```

校验器检查语法与引用。另行检查关系 ID、来源范围、声明状态、角色与实例的区别、互斥分支、消息方向和未知项。页面从总览通过节点的 Navigate to view 下钻，Open details 查看来源，Sequence 查看互斥框。未验证的运行行为不要写成事实。
