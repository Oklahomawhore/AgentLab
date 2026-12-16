# Agent Atlas 三维样例

下载后直接打开 [index.html](index.html)。同一页包含六份公开源码模型与一个 RedRSI-Serve 对照。拖动旋转，按住 Shift 拖动平移，也可用方向键、加减键和 Home。点角色可查看该角色的请求，点轨迹步骤会同步选择负责的角色。切换工程会清除当前页临时导入的请求和记忆，以及手动指定的仓库目录。

## 查看依据

星数为 2026 年 12 月 16 日读取的 GitHub 仓库快照。表中链接指向分析的具体提交。各样例覆盖表中指明的入口，不代表整个仓库。星数不代表单个示例的质量。

| 仓库和入口 | GitHub Stars | 建议先看 | 数据 |
| --- | ---: | --- | --- |
| [n8n-io/n8n](https://github.com/n8n-io/n8n/blob/7240fb586f1a310d49455466bbd8614b7a487be5/packages/%40n8n/ai-workflow-builder.ee/evaluations/fixtures/reference-workflows/multi-agent-research.json#L41-L51) | 214291 | 评测工作流的四个 agentTool 怎样接收不同字段 | [n8n.json](n8n.json) |
| [anthropics/claude-agent-sdk-demos](https://github.com/anthropics/claude-agent-sdk-demos/blob/826b268506a5f3707623c9e6140b200befcbebae/research-agent/research_agent/agent.py#L109-L116) | 2837 | 研究员如何写笔记，分析师和写作者如何读回文件 | [claude.json](claude.json) |
| [langchain-ai/deepagents](https://github.com/langchain-ai/deepagents/blob/d7f43d63690854c5f0541ea1aaa2afa8ab5a50fd/examples/deep_research/agent.py#L51-L59) | 32031 | 点击虚线的通用子代理，检查注册条件 | [deepagents.json](deepagents.json) |
| [langchain-ai/open_deep_research](https://github.com/langchain-ai/open_deep_research/blob/1b7d2e80db9faa586165c60e09096dbbfd483a64/src/open_deep_research/deep_researcher.py#L202-L214) | 12671 | 点击压缩，比较回传摘要和 raw_notes | [research.json](research.json) |
| [langchain-ai/langchain](https://github.com/langchain-ai/langchain/blob/3ee2575da492966414032360e45f798945f730d2/libs/langchain_v1/langchain/agents/factory.py#L1052-L1064) | 150851 | 天气工具分支和直接回答的区别 | [langchain.json](langchain.json) |
| [nanocoai/nanoclaw](https://github.com/nanocoai/nanoclaw/blob/9acb292ed3e78b5a38beb55bd201ace5d3521d58/container/agent-runner/src/providers/claude.ts#L245-L265) | 31302 | 会话续接和压缩前的归档钩子 | [nanoclaw.json](nanoclaw.json) |

这些模型是按源文件和提示词人工核对的静态推演。工具清单以所选入口为限。未运行第三方服务、申请凭据、调用付费模型或发送邮件。没有据此推断真实 token、分支频率或实际输出。未内嵌的长提示词和工具说明可通过行号打开原仓库。GitHub 链接需要网络。选择 VS Code 时应指定对应提交的本地检出目录。

## 在仓库根目录重新生成

```sh
python skills/map-agent-system/scripts/build.py examples/showcase/n8n.json --compare examples/showcase/claude.json examples/showcase/deepagents.json examples/showcase/research.json examples/showcase/langchain.json examples/showcase/nanoclaw.json examples/agent-atlas/agent-atlas.json -o examples/showcase/index.html
node tools/check_showcase.cjs
```

更新任何示例时，保留最小必要的源码片段并复核提交号、引用和路径范围。发布时可加 `--check-schema` 检查每个文档，需要 `jsonschema`。检查脚本不请求 GitHub，只检验内嵌模型、链接结构、角色和步骤关联、镜头以及教学模板。第三方源码内容按其各自的许可条款使用，见[来源与许可](NOTICES.md)。
