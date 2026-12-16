# Agent Architecture Lab

用 `$map-agent-system` 追踪 Agent 的一次任务。点开角色和步骤，核对 system、user 模板、工具说明、完整 SKILL.md 和记忆原文。临时导入请求记录后，可以查看实际消息和同一步的多次尝试。

**[打开 3D 工程对照页](examples/showcase/index.html)** · [样例入口、范围与复现命令](examples/showcase/README.md)

在 n8n、Claude SDK、Deep Agents、Open Deep Research、LangChain、NanoClaw 与 RedRSI-Serve 之间切换。拖动旋转，Shift 拖动平移，点击角色或步骤查看对应上下文。可切回 2D。右上方的架构图谱收录 12 种教学示例，与源码推演分开展示。

**[打开 RedRSI 单页](examples/agent-atlas/index.html)** · [可编辑 JSON](examples/agent-atlas/agent-atlas.json) · [运行与源码跳转](docs/atlas-runtime.md) · [记忆展示 SOP](skills/map-agent-system/references/memory.md)

下载或克隆后用浏览器打开示例 HTML。目录不同可在「VS Code」里设置目标仓库根目录。内置的是源码证据，真实消息、经验和笔记由阅读者在本机临时载入。旧版 [LikeC4 模型](examples/redrsi-map/agent-map.c4) 仍可使用。

**候选方案一定会进入 GPU 队列吗？** 在 [RedRSI-Serve 示例](https://github.com/redai-studio/RedRSI-Serve/tree/eb234efd27864f8658d367b31259852d7ae29716) 中，调度器发现重复补丁时，会在 [CPU 预检阶段直接写入回执并返回](https://github.com/redai-studio/RedRSI-Serve/blob/eb234efd27864f8658d367b31259852d7ae29716/redrsi_serve/orchestration/scheduler.py#L401-L407)。打开图中的「候选调度器」→「异步回执」→ **Sequence**，可以对照提前返回和正常评测两条路径。

## 在自己的项目里用

把 [`skills/map-agent-system/`](skills/map-agent-system/) 整个文件夹复制到编码助手的技能目录，保留 `references/`、`assets/` 和 `scripts/`。例如，使用 Codex 时可以放在 `~/.codex/skills/map-agent-system/`。已有同名目录时，先比较本地修改。

在目标仓库打开新会话，试试下面的请求。

> 用 $map-agent-system 追踪一条任务从提交到返回的路径。找出谁决定下一步，哪段记忆进入了模型输入，以及哪个分支会提前返回。给关键关系标上源码位置，生成可编辑模型和本地网页。

使用宿主的源码搜索能力即可开始分析。默认不启动目标服务。图中区分仅声明、条件可达、推断和待核实的关系。源码能说明哪些路径可能发生，确认一次请求实际走过哪条路径还需要运行证据。

## 本地构建原文查看器

使用 Python 3.10+ 标准库，或直接打开 [viewer.html](skills/map-agent-system/assets/viewer.html) 导入模型。

```sh
python skills/map-agent-system/scripts/build.py examples/agent-atlas/agent-atlas.json -o examples/agent-atlas/index.html
node tools/check_atlas.cjs
node tools/check_showcase.cjs
```

首条命令打包模型。第二条是可选的回归检查。需要校验模式时，安装 jsonschema 后给打包命令加 `--check-schema`。详见[制作约定](skills/map-agent-system/references/atlas.md)。

## 兼容旧版 LikeC4 示例

准备 Node.js 22.23.3 或更高版本和 npm。在仓库根目录运行以下命令。首次使用需要下载指定版本的 LikeC4。

```sh
cd examples/redrsi-map
npm exec --yes --package=likec4@1.61.1 -- likec4 validate --max-warnings 0 .
npm exec --yes --package=likec4@1.61.1 -- likec4 build --output-single-file -o ./site .
```

用浏览器打开生成的 `site/index.html`。单击节点后用 **Navigate to view** 进入子图，**Open details** 查看证据。沿着「模型客户端」还可以查到 [运行概览进入模型前如何筛选字段](https://github.com/redai-studio/RedRSI-Serve/blob/eb234efd27864f8658d367b31259852d7ae29716/redrsi_serve/nested_workflow.py#L761-L769)。

## 修改和分享

- [Skill 入口](skills/map-agent-system/SKILL.md) 给出分析步骤。[取证指南](skills/map-agent-system/references/discovery.md) 解释如何区分角色、通信、记忆与能力声明。
- [建模约定](skills/map-agent-system/references/profile.md) 说明关系方向、证据标签和离线页面处理。更改词表时同步更新示例模型的前缀，并重新校验和构建。
- [设计说明](docs/guide.md) 介绍模型和视图如何配合。新增示例时请标明仓库版本、分析范围、已核实路径和未决项。
- 分享模型和网页前，检查私有路径、密钥、原始提示和用户数据。旧版 LikeC4 网页可能引用远程字体或图标。分发含 LikeC4 的构建产物时，请保留 [LikeC4 许可声明](examples/redrsi-map/LIKEC4-LICENSE.txt)。

## 许可证

本项目采用 [MIT 许可证](LICENSE)。单独分发 Skill 时，请保留目录中的 [LICENSE](skills/map-agent-system/LICENSE) 文件。
