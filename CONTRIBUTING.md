# Contributing to Agent Architecture Lab (Agent Atlas)

We welcome contributions — especially **new X-Ray dissections of popular open-source AI Agent projects** for the [Interactive Showcase](examples/showcase/index.html), new trace importers, and viewer improvements.

## Add an Open-Source Agent to the Showcase

1. **Install the Skill** (`skills/map-agent-system/`) in your coding assistant (Claude Code, Codex, Cursor, Windsurf, or Antigravity).
2. **Checkout a pinned commit** (40-char SHA) of the target open-source repository.
3. **Generate the model** (`examples/showcase/<slug>.json`) with `project.github` (`owner/repo`) and `project.revision` (40-char SHA).
4. **Mechanically verify and hydrate excerpts** against your local checkout:
   ```sh
   python skills/map-agent-system/scripts/build.py examples/showcase/<slug>.json \
     --repo /path/to/target-repo --hydrate --write-json --lint --check-schema --strict-secrets
   ```
5. **Rebuild the showcase** and run all regression checks:
   ```sh
   python skills/map-agent-system/scripts/build.py examples/showcase/n8n.json --compare \
     examples/showcase/claude.json \
     examples/showcase/deepagents.json \
     examples/showcase/research.json \
     examples/showcase/langchain.json \
     examples/showcase/nanoclaw.json \
     examples/showcase/<slug>.json \
     examples/agent-atlas/agent-atlas.json \
     -o examples/showcase/index.html

   python tools/check_build_cli.py
   node tools/check_atlas.cjs
   node tools/check_context.cjs
   node tools/check_showcase.cjs
   ```
6. **Add attribution** in [examples/showcase/NOTICES.md](examples/showcase/NOTICES.md) and open a PR.

## Evidence Rules (Non-Negotiable)

- **No fabricated numbers**: Never guess token counts, branch probabilities, or latency without an imported runtime trace.
- **No unverified claims**: Every role, context change, tool, skill, and memory edge must trace back to a relative `path` + `line` in `sources`.
- **No secrets or private paths**: Run `--strict-secrets` before committing. Never embed local absolute paths.
