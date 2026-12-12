# 🧠 Project Memory & Architecture Log: AI Agents Skills Workspace

## 📌 Project Overview
* **Repository**: [`polymath-void/ai-agents-skills-workspace`](https://github.com/polymath-void/ai-agents-skills-workspace)
* **Primary Target**: Centralized modular skills, rules, and integration capabilities workspace for Antigravity AGY, Gemini CLI, Hermes, and custom AI agents.
* **Version**: `v3.3.0` (Comprehensive 191-Package Synchronized Ecosystem)

---

## 🛠️ High-Valued Realtime Problem-Solving Skills Catalog

The repository contains **191 total skill packages** organized into **`system-skills/` (24 packages)** and **`user-skills/` (167 packages)** spanning 11 core domains. Machine-readable index: [`registry.json`](registry.json) (repo-relative, zero absolute paths, regenerated with `python3 organize_skills.py --registry`).

1. **System & Runtime Platform (24 skills)**: Antigravity builtins, NodeOS installer, Termux environment, QA analyzer, safe filesystem, automation, workflow migration, and service daemons.
2. **Official Android & Modern Jetpack Architecture (35 skills)**: Google's official Android developer skill suite, Android Ninja master architecture, Navigation 3, Compose styles, edge-to-edge, LiteRT on-device inference, and Droid Agent.
3. **Autonomous Swarm & Frontier Reasoning Protocols (24 skills)**: OmniSwarm mesh, Synaptic Hyper Mesh, FreeAgent mesh, Muse Agent, Nemotron reasoning, TokenHarbor, Apex Fabric, Agents Playground, ComputeRes, and SyntyCode.
4. **Polymath Ecosystem & Native AI Engine (5 skills)**: Polymath Core telemetry & hardware HUD, Polymath-AI runtime, on-device subagent delegation, Jage semantic AST VCS, and JS extester.
5. **Terminal Browser & Web Intelligence (3 skills)**: Terminal Browser fast-path content negotiation, semantic AXTree pruning, and generative TUI.
6. **Cloud, BigQuery & Data Engineering (23 skills)**: BigQuery ML, BigFrames, DTS, Graph, Dataform, dbt, Cloud Composer troubleshooting, Dataflow Beam, Spark, and accidental data loss prevention.
7. **Universal Agent Operations, Memory & Meta-Skills (43 skills)**: Skill crafting, AgentSkills open standard (`agentskills-spec`), MCP server builder (`mcp-builder`), full Gemini CLI skills suite (`gemini-agent-tui`, `gemini-async-pr-review`, `gemini-behavioral-evals`, `gemini-ci`, `gemini-code-reviewer`, `gemini-docs-changelog`, `gemini-docs-writer`, `gemini-github-issue-creator`, `gemini-pr-address-comments`, `gemini-pr-creator`, `gemini-review-duplication`, `gemini-string-reviewer`, `gemini-tui-tester`), codebase inspection, AGENTS.md lifecycle, workspace context helper, cloud backup assistance, and Hermes suite.
8. **Piuu Launcher Fleet & Reference Architectures (4 skills)**: C native core, Compose launcher UI, electron desktop studio, and PiP side-edge assist.
9. **Engineering Quality, Review & Release Gates (16 skills)**: Adversarial review, code reviewer with per-language rule packs, PR review, Karpathy and zero-hallucination coding discipline, ship-gate pre-production audit, dependency auditor, performance profiler, security guidance, senior architect/backend/security, self-eval, skill-doctor, spec-driven workflow, and focused-fix.
10. **Research, Deep Work & Onboarding Protocols (6 skills)**: Deep research with source triangulation, deep-work time blocking, research router, grill-me plan interrogation, codebase onboarding, and LLM cost optimization.
11. **Environment Security & Package Operations (8 skills)**: Env sentinel drift guard, env secrets manager, npm package publishing, project cloud backup, KernelSU / GKI root operations, MCP server builder, Gemini Android assistant protocol, and Claude Android Ninja variant.

---

## 🔒 Account & Sync Strategy
- **Skills Workspace GitHub Account**: `polymath-void`
- **Installation & Runtime Link Locations**:
  - `~/.gemini/antigravity-cli/skills/`
  - `~/.gemini/antigravity-cli/builtin/skills/`
  - `~/.gemini/config/skills/`
  - `~/.gemini/config/plugins/android-skills/skills/`
  - `~/Projects/.agents/skills/`

---

## 🗂️ Skill Register (`registry.json`)

Single source of truth for skill metadata. Generated, never hand-edited:

```bash
python3 organize_skills.py --registry                                    # from frontmatter only
python3 organize_skills.py --registry --merge ~/path/to/local/registry.json   # inherit triggers/depends_on/workers
```

- **Schema**: `schema_version 2.0` — `skills[name].{group,path,version,description,nested_skills,triggers,depends_on}`, plus `dependencies` and `workers`.
- **Path standard**: repo-relative (`user-skills/<name>/SKILL.md`) — no absolute paths, no symlinks.
- **Metadata source**: YAML frontmatter in every `SKILL.md` (`name` must equal the directory name, `description` is mandatory and quoted when it contains `:`).
- **Consumers**: agents resolve a skill by name → `path`; multi-skill packages (`hermes`, `android-tools`, `github`, `agent-rules`) expose `nested_skills`.
- **Name collisions** across groups are qualified (`system-skills/<name>`, `user-skills/<name>`) and listed under `duplicates`.

---

## 🛠️ Interconnected Tools Library (Complete 51-Tool Suite)
- **Tools Library**: [`polymath-void/AI-Agents-Workspace-Tools-Library`](../AI-Agents-Workspace-Tools-Library) (`51 pure-Python tools across 4 categories`).
- **Interconnection Matrix & Gap Analysis**: [`TOOL_DEPENDENCIES_AND_GAPS.md`](TOOL_DEPENDENCIES_AND_GAPS.md).
- **Active Operational Tool Suite**:
  1. `wc-cloud-backup` (Autonomous incremental snapshot creator, Google Drive sync & retention pruning)
  2. `wc-skill-pack` (Automated `SKILL.md` YAML frontmatter linter, checker & packager)
  3. `wc-git-sync` (Multi-branch git synchronizer `main` <-> `master`)
  4. `wc-cloud-repo-watch` (Autonomous cloud git repository fleet management and device auth)
  5. `wc-elf-align` (ELF binary 16KB memory page-alignment validator for Android 15/16)
  6. `wc-adb-bridge` (Termux wireless ADB connection manager, device discovery & screencap)
  7. `wc-kernel-builder` (Android GKI Linux Kernel compilation manager & AnyKernel3 packager)
  8. `wc-hermes-adapter` (Hermes JSON session and multi-agent protocol translator)
  9. `wc-electron-runner` (Headless Electron IPC security auditor & plugin simulator)
  10. `wc-agy-session` (Antigravity AGY transcript JSONL analyzer & token density counter)
  11. `wc-native-ai` (Native AI subsystem coordinator & Wake->Sleep lifecycle controller)
