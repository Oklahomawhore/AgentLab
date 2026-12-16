<div align="center">

# Agent Atlas

### **X-Ray for AI Agent Codebases — Static Forensics, Context Diffs & Zero-Dependency 3D Architecture Viewer**

[![Live 3D Demo](https://img.shields.io/badge/Live%20Demo-3D%20Showcase-2563eb?style=for-the-badge&logo=githubpages&logoColor=white)](https://oklahomawhore.github.io/agent-architecture-lab/)
[![License: MIT](https://img.shields.io/badge/License-MIT-f59e0b?style=for-the-badge)](LICENSE)
[![Skill v0.4.0](https://img.shields.io/badge/Skill-v0.4.0-10b981?style=for-the-badge)](skills/map-agent-system/SKILL.en.md)
[![Offline HTML](https://img.shields.io/badge/Output-Single--File%20Offline%20HTML-6366f1?style=for-the-badge)](skills/map-agent-system/assets/viewer.html)

**English** · [简体中文](README_zh.md) · [Interactive 3D Showcase](https://oklahomawhore.github.io/agent-architecture-lab/) · [Contributing](CONTRIBUTING.md)

</div>

---

**In one sentence**: Drop a portable Skill into your coding assistant (Claude Code, Codex, Cursor, Antigravity) to forensically dissect any AI Agent codebase — **who decides next, what the LLM actually receives on every step, how context is filtered/compressed/dropped across handoffs, and which branches exit early** — then ship a **single-file, zero-dependency, offline 2D/3D HTML viewer** where every claim jumps straight to exact file paths and line numbers.

> **No server. No API keys. No running untrusted target code. No fabricated token counts.**

---

## Why Agent Atlas?

Reading a real multi-agent repository usually breaks down in four places:

| Pain Point in Multi-Agent Codebases | What Diagram Generators Do | What Runtime Tracers Do | What **Agent Atlas** Does |
|---|---|---|---|
| **Role confusion** (multiple roles sharing one `Worker` class) | Draws one box per class | Shows flat spans | Separates roles by **decision authority** with exact code evidence |
| **Context black box** (prompts scattered across builders & branches) | Ignores prompt assembly | Shows 1 noisy run only | Traces **backwards from the final LLM call** to list every segment, condition, and diff (`keep / filter / compress / truncate / drop`) |
| **Phantom capabilities** (tools registered or `SKILL.md` on disk, never injected) | Lists everything in the folder | Hard to prove absence | Strictly separates **declared → loaded → visible to LLM → invoked** |
| **Static vs. Runtime confusion** | Guesses hot paths | No static branch coverage | Keeps **Static Analysis** separate from **Imported Runs** (OTel / OpenAI / Anthropic logs) |

---

## Interactive 3D Showcase (7 Real-World Agent Systems)

Explore real, commit-pinned forensic dissections side by side in the **[Live 3D Showcase](https://oklahomawhore.github.io/agent-architecture-lab/)** (supports **2D / 3D**, **Dark / Light Mode**, **EN / 中文**, and direct GitHub / VS Code line jumps):

| Project | Stack | What to Inspect First | Data |
|---|---|---|---|
| **[n8n](https://github.com/n8n-io/n8n)** | Workflow JSON | How 4 `agentTool` specialists receive different fields from one orchestrator | [n8n.json](examples/showcase/n8n.json) |
| **[Claude Agent SDK Demos](https://github.com/anthropics/claude-agent-sdk-demos)** | Anthropic SDK | How researcher writes notes while analyst & writer read files back | [claude.json](examples/showcase/claude.json) |
| **[Deep Agents](https://github.com/langchain-ai/deepagents)** | LangGraph | Click the dashed conditional general-purpose subagent to inspect registration guards | [deepagents.json](examples/showcase/deepagents.json) |
| **[Open Deep Research](https://github.com/langchain-ai/open_deep_research)** | LangGraph | Click the compression step to compare `compressed_research` vs. `raw_notes` | [research.json](examples/showcase/research.json) |
| **[LangChain v1 Agents](https://github.com/langchain-ai/langchain)** | LangChain | Tool-call loop vs. direct-answer branch in `factory.py` | [langchain.json](examples/showcase/langchain.json) |
| **[NanoClaw](https://github.com/nanocoai/nanoclaw)** | TypeScript | Session resumption and pre-compaction archive hooks | [nanoclaw.json](examples/showcase/nanoclaw.json) |
| **RedRSI-Serve** | Shared Blackboard | Full 9-role blackboard system with memory SOP, preflight retry & early-exit branches | [agent-atlas.json](examples/agent-atlas/agent-atlas.json) |

Plus **12 interactive architecture pattern guides** (Blackboard, Supervisor, Hierarchy, Pipeline, Fan-out/Fan-in, Router, Handoff, Evaluator/Optimizer, Group Chat, Peer Network, Debate/Judge, Single Agent/ReAct) — strictly isolated from project facts so teaching diagrams never pollute real code evidence.

---

## Quick Start (30 Seconds)

### 1. Use the Skill on Your Own Agent Repository

Copy [`skills/map-agent-system/`](skills/map-agent-system/) into your coding assistant's skills directory (keep `references/`, `assets/`, and `scripts/`):

- **Codex**: `~/.codex/skills/map-agent-system/`
- **Claude Code**: `~/.claude/skills/map-agent-system/` (or `.claude/skills/map-agent-system/`)
- **Cursor / Antigravity**: Copy into your workspace or global skills folder.

Open a session in your target repository and paste:

> Use `$map-agent-system` to dissect this repository. Trace one request from entry to response: identify decision-making roles, exact model inputs per step, shared memory, tool/skill activation, and failure/early-exit branches. Verify every source reference with `build.py --repo . --hydrate --strict-secrets` and generate an offline `index.html`.

### 2. Verify, Hydrate & Package with `build.py` (Zero External Dependencies)

`build.py` uses only **Python 3.10+ stdlib** and closes the anti-hallucination loop mechanically:

```sh
# Mechanically verify every source path/line against your local repo,
# auto-hydrate exact code excerpts (prevents LLM transcription drift),
# scan for accidental API keys, and build a single-file offline HTML:
python skills/map-agent-system/scripts/build.py agent-atlas.json \
  --repo /path/to/target-repo --hydrate --write-json --strict-secrets \
  -o index.html

# Compare multiple Agent architectures in a single interactive page:
python skills/map-agent-system/scripts/build.py a.json --compare b.json c.json -o showcase.html

# Lint-only mode (ideal for CI or agent self-healing loops):
python skills/map-agent-system/scripts/build.py agent-atlas.json --repo . --lint --check-schema --json-report
```

### 3. Overlay Real Runtime Traces (OpenTelemetry / OpenAI / Anthropic Logs)

Convert existing runtime logs into `agent-atlas/2` runs JSON and import them directly in the browser (in-memory only, never mutating static facts):

```sh
python skills/map-agent-system/scripts/import_trace.py otlp-spans.json \
  --model agent-atlas.json --step-map llm.plan=plan -o runs.json
```

Then click **Import → Import Runs JSON** in the viewer to compare static prompt templates against observed messages and token deltas.

---

## How It Works

```text
  Coding Assistant (Claude Code / Codex / Cursor / Antigravity)
        │  Follows map-agent-system Skill (evidence rules + anti-patterns)
        ▼
  agent-atlas.json  (agent-atlas/2 schema)
        │  build.py --repo . --hydrate --strict-secrets (zero-dep Python stdlib)
        ▼
    index.html      (120 KB self-contained offline 2D/3D viewer, strict CSP)
        ▲
        │  Optional in-browser overlay (memory-only)
  OTel / OpenAI / Anthropic Traces (via import_trace.py)
```

---

## Security & Offline Guarantees

- **Strict CSP**: `default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'` — zero network calls until you explicitly click a GitHub or VS Code link.
- **Built-in Secret Guard**: `--strict-secrets` blocks OpenAI, Anthropic, GitHub, AWS, Bearer, and private-key literals from being embedded into shareable HTML.
- **No Local Path Leakage**: Source references store relative paths only; your local VS Code root lives solely in the browser session.

---

## Development & Verification

```sh
# Test build.py (--repo, --hydrate, --lint, --strict-secrets) and import_trace.py
python tools/check_build_cli.py

# Run zero-dependency viewer regression suites (Node.js 20+)
node tools/check_atlas.cjs
node tools/check_context.cjs
node tools/check_showcase.cjs
```

---

## Repository Structure

```text
skills/map-agent-system/     # Portable Skill package (copy this to your coding agent)
├── SKILL.md / SKILL.en.md   # Trigger rules & forensic workflow (ZH / EN)
├── assets/
│   ├── atlas.schema.json    # JSON Schema 2020-12 contract (agent-atlas/2)
│   └── viewer.html          # Zero-dep offline 2D/3D viewer (Light/Dark + EN/ZH)
├── references/              # Context forensics, anti-patterns, memory SOP, contract
└── scripts/
    ├── build.py             # Validator, repo verifier, excerpt hydrator & HTML packager
    └── import_trace.py      # OTLP / OpenAI / Anthropic trace converter
examples/
├── showcase/                # 7-project interactive 3D comparison & JSON models
└── agent-atlas/             # Full RedRSI-Serve blackboard reference dissection
tools/                       # Regression test suites (Python & Node.js)
docs/                        # Design specs, architecture notes & research
```

---

## License

MIT License — see [LICENSE](LICENSE). Third-party source excerpts in showcase examples remain under their respective licenses; see [examples/showcase/NOTICES.md](examples/showcase/NOTICES.md).
