# Agent Architecture Lab

用 `$map-agent-system` 追踪一次 Agent 任务，从源码找到决策点、模型输入、工具调用和结果返回路径。输出一份可编辑的 [LikeC4 模型](examples/redrsi-map/agent-map.c4) 和一张能展开细节的本地网页。节点和关系标注了来源，方便带着问题回到代码。

**候选方案一定会进入 GPU 队列吗？** 在 [RedRSI-Serve 示例](https://github.com/redai-studio/RedRSI-Serve/tree/eb234efd27864f8658d367b31259852d7ae29716) 中，调度器发现重复补丁时，会在 [CPU 预检阶段直接写入回执并返回](https://github.com/redai-studio/RedRSI-Serve/blob/eb234efd27864f8658d367b31259852d7ae29716/redrsi_serve/orchestration/scheduler.py#L401-L407)。打开图中的「候选调度器」→「异步回执」→ **Sequence**，可以对照提前返回和正常评测两条路径。

## 在自己的项目里用

把 [`skills/map-agent-system/`](skills/map-agent-system/) 整个文件夹复制到编码助手的技能目录，保留 `references/` 和 `assets/`。例如，使用 Codex 时可以放在 `~/.codex/skills/map-agent-system/`。已有同名目录时，先比较本地修改。

在目标仓库打开新会话，试试下面的请求。

> 用 $map-agent-system 追踪一条任务从提交到返回的路径。找出谁决定下一步，哪段记忆进入了模型输入，以及哪个分支会提前返回。给关键关系标上源码位置，生成可编辑模型和本地网页。

使用宿主的源码搜索能力即可开始分析。默认不启动目标服务。图中区分仅声明、条件可达、推断和待核实的关系。源码能说明哪些路径可能发生，确认一次请求实际走过哪条路径还需要运行证据。

## 本地构建示例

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
- 分享模型和网页前，检查私有路径、密钥、原始提示和用户数据。生成的网页可能引用远程字体或图标。分发含 LikeC4 的构建产物时，请保留 [LikeC4 许可声明](examples/redrsi-map/LIKEC4-LICENSE.txt)。

## 许可证

本项目采用 [MIT 许可证](LICENSE)。单独分发 Skill 时，请保留目录中的 [LICENSE](skills/map-agent-system/LICENSE) 文件。
