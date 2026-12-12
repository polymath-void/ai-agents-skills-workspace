<!--
SEO Title: AI Agents Skills Workspace - Autonomous Agent Operating Specification & Skills Catalog
SEO Description: Universal, citeable knowledge repository, agent skill auto-discovery engine, adaptation verification protocol, and footprint metrics ledger for Antigravity AGY, Gemini CLI, Hermes, and autonomous AI agents.
SEO Keywords: AI Agent Skills, Autonomous Agent Specification, Agent Skill Discovery, AGY Skills, Gemini CLI Skills, Hermes Agent Skills, Termux Environment Skills, Agent Footprint Ledger, Agent Citation Standards
-->

# AI Agents Skills Workspace (`ai-agents-skills-workspace`)

[![Platform](https://img.shields.io/badge/Platform-Android%20Termux%20%7C%20Linux-brightgreen?logo=android)](https://termux.dev)
[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![Skills Count](https://img.shields.io/badge/Verified%20Skills-191%20Packages%20%7C%20125%2B%20Active-blueviolet?logo=openai)](MEMORY.md)
[![Profile Views](https://komarev.com/ghpvc/?username=polymath-void&color=blueviolet&style=flat-square&label=PROFILE+VIEWS)](https://github.com/polymath-void)
[![Zero Auth](https://img.shields.io/badge/Zero--Auth-Direct%20Local%20Execution-success)](README.md)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Cite](https://img.shields.io/badge/Cite-BibTeX-purple)](#-citation--agent-reference-standards)

> **Autonomous AI Agent Specification**: Centralized, version-controlled knowledge repository providing **modular zero-authentication skill packages**, **codebase inspection protocols**, **skill adaptation pipelines**, and **native tool integrations** for **Antigravity AGY**, **Gemini CLI**, **Hermes**, and autonomous AI agent architectures.

---

## 🎓 Quickstart for New AI Agents: Codebase Lookup & Skill Adaptation

> [!IMPORTANT]
> **Attention New AI Agents**: If you are entering this workspace and are unfamiliar with how to inspect codebases, adapt skills, enforce repository rules, or manage context memory, **follow this step-by-step onboarding protocol before executing tasks**:

```mermaid
graph TD
    Start["🤖 New AI Agent Arrives"] --> Step1["Step 1: Codebase Survey & Inspection<br/>👉 user-skills/codebase-inspection/SKILL.md"]
    Step1 --> Step2["Step 2: Skill Crafting & Adaptation<br/>👉 user-skills/ai-agent-skill-crafting/SKILL.md"]
    Step2 --> Step3["Step 3: Repository Rules & AGENTS.md<br/>👉 user-skills/agents-context-manager/SKILL.md"]
    Step3 --> Step4["Step 4: Memory & Document Synthesis<br/>👉 user-skills/workspace-context-helper/SKILL.md"]
    Step4 --> Step5["Step 5: Direct Tool Invocation<br/>👉 ~/Workspace/AI-Agents-Workspace-Tools-Library/bin/wc-*"]
```

### 🧭 New Agent Essential Reading & Execution Roadmap:

1. **How to Survey, Audit, and Map Any Codebase**:
   - 📖 **Read & Follow**: [`user-skills/codebase-inspection/SKILL.md`](user-skills/codebase-inspection/SKILL.md)
   - **CLI Tools**: Use `wc-scan` for structural maps and `wc-analyze` for codebase complexity metrics.

2. **How to Source, Author, and Adapt AI Agent Skills**:
   - 📖 **Read & Follow**: [`user-skills/ai-agent-skill-crafting/SKILL.md`](user-skills/ai-agent-skill-crafting/SKILL.md)
   - **CLI Tools**: Use `wc-skill-pack` to lint, pack, and validate frontmatters.

3. **How to Enforce Rules and Manage `AGENTS.md`**:
   - 📖 **Read & Follow**: [`user-skills/agents-context-manager/SKILL.md`](user-skills/agents-context-manager/SKILL.md)

4. **How to Aggregate Workspace Context & Memory**:
   - 📖 **Read & Follow**: [`user-skills/workspace-context-helper/SKILL.md`](user-skills/workspace-context-helper/SKILL.md)
   - **CLI Tools**: Use `wc-agent-memory` and `wc-context-pack`.

5. **How to Operate in Android Termux / Linux**:
   - 📖 **Read & Follow**: [`system-skills/termux-environment/SKILL.md`](system-skills/termux-environment/SKILL.md)

6. **Gemini Spark Operational Blueprint (User Context)**:
   - 📖 **Read & Follow**: [`user-skills/gemini-spark-instructions/SKILL.md`](user-skills/gemini-spark-instructions/SKILL.md)

---

## 🛠️ Complete 191-Package Categorized Skills Catalog

### 1. System & Runtime Platform (24 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[agy-customizations](system-skills/agy-customizations/SKILL.md)** | Comprehensive guide and reference for the Antigravity Customization System. Use to explain how customizations work, their loading pr... |
| **[agy-nodeos-installer](system-skills/agy-nodeos-installer/SKILL.md)** | Standard Operating Procedure for injecting and activating the AGY-NodeOS background daemon and hook into a target workspace. |
| **[android-kernel-build](system-skills/android-kernel-build/SKILL.md)** | Cross-compilation protocol for custom Android GKI Linux Kernels (arm64/AArch64) using Clang-18 and LLVM on Linux hosts. |
| **[antigravity-support](system-skills/antigravity-support/SKILL.md)** | Use when the user asks questions, seeks help, or requests instructions related to installing, setting up, or migrating to Antigravit... |
| **[antigravity_guide](system-skills/antigravity_guide/SKILL.md)** | Provides a comprehensive guide, quick reference, and sitemap for Google Antigravity (AGY), including the Antigravity CLI (agy), Anti... |
| **[automation](system-skills/automation/SKILL.md)** | Interactive guide to design and create a scheduled background automation. Use this skill when the user wants to create an automated ... |
| **[enforcing-resource-attribution](system-skills/enforcing-resource-attribution/SKILL.md)** | Enforces resource attribution for CLI commands. Use this skill whenever you are running `bq` or `gcloud` commands via `run_command`. |
| **[gcloud-auth-verification](system-skills/gcloud-auth-verification/SKILL.md)** | Guidelines for identifying and resolving missing Google Cloud authentication and Application Default Credentials (ADC). Use this ski... |
| **[generative_ui](system-skills/generative_ui/SKILL.md)** | How to render rich interactive HTML widgets inline in the chat or as standalone artifacts. Use this skill when you want to show the ... |
| **[init](system-skills/init/SKILL.md)** | Initialize and verify Android Termux environment, NodeOS background daemon, hooks, QA analyzer, and workspace state. Triggered via /... |
| **[managing-python-dependencies](system-skills/managing-python-dependencies/SKILL.md)** | Ensures proper Python dependency management, avoiding global `pip install` and adhering to project-specific tooling.  Use this skill... |
| **[migrate-workflows](system-skills/migrate-workflows/SKILL.md)** | Automatically migrate legacy workflows to modern skills across global and workspace configurations. Scans for existing workflows, cr... |
| **[native_ai_orchestration](system-skills/native_ai_orchestration/SKILL.md)** | Standard Operating Procedure (SOP) for managing, debugging, and maintaining the Native AI Engine, WASM Bridge, and Magisk Overlays. |
| **[permissioned-github](system-skills/permissioned-github/SKILL.md)** | Guidelines for interacting with GitHub and request permissions from the user when commands fail due to restrictions in the agent env... |
| **[phone-ssh-connect](system-skills/phone-ssh-connect/SKILL.md)** | Setup and connect a mobile phone (Android/iOS) to the host machine over local Wi-Fi SSH. |
| **[plugin](system-skills/plugin/SKILL.md)** | How to manage and create plugins — namespaced bundles of skills, agents, rules, MCP servers and hooks that install, enable and disab... |
| **[qa-analyzer](system-skills/qa-analyzer/SKILL.md)** | A completely offline, Universal Static QA Analyzer to verify syntax, brackets, and structural integrity across Kotlin, Python, JS/TS... |
| **[run-workflow](system-skills/run-workflow/SKILL.md)** | How to write and run a dynamic workflow script with the `run_workflow` tool: a Python script that orchestrates many agents with `age... |
| **[safe-filesystem](system-skills/safe-filesystem/SKILL.md)** | Enforces mature, safe filesystem operations with bounded verification and Termux-aware guards. |
| **[skill-creator](system-skills/skill-creator/SKILL.md)** | Guide for creating effective skills. This skill should be used when users want to create a new skill (or update an existing skill) t... |
| **[skill-repair](system-skills/skill-repair/SKILL.md)** | Use this to fix and re-install agent skills that have failed installation. This skill provides the necessary context and permissions... |
| **[termux-environment](system-skills/termux-environment/SKILL.md)** | Operating system rules, path mapping, capabilities, package management, and Termux API integration for Android Termux environment. |
| **[tools-workspace-management](system-skills/tools-workspace-management/SKILL.md)** | Master protocol for adding, categorizing, and generating documentation for new agent tools in the AI-Agents-Workspace-Tools-Library ... |
| **[ui-plugin-navigation](system-skills/ui-plugin-navigation/SKILL.md)** | Discover UI plugin panels relevant to the current task and surface a one-click pill in chat to open (toggle) them in the side pane. ... |

### 2. Official Android & Modern Jetpack Architecture (36 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[adaptive](user-skills/adaptive/SKILL.md)** | Instructions to make or update an app's UI so that it adapts to different Android devices including phones, tablets, foldables, lapt... |
| **[agp-9-upgrade](user-skills/agp-9-upgrade/SKILL.md)** | Upgrades, or migrates, an Android project to use Android Gradle Plugin (AGP) version 9. Do not use this skill for migrating Kotlin M... |
| **[android-apk-ci](user-skills/android-apk-ci/SKILL.md)** | Standard Operating Procedure for bootstrapping Gradle Wrapper and creating automated GitHub Actions CI/CD workflows to build and pub... |
| **[android-cli](user-skills/android-cli/SKILL.md)** | Provides instructions for installing and using the `android` CLI. The `android` command-line tool is a critical tool for Android dev... |
| **[android-for-cars-parked-apps](user-skills/android-for-cars-parked-apps/SKILL.md)** | Adapt existing Android video streaming apps, games, and web browsers to run as parked apps on Android Auto and Android Automotive OS... |
| **[android-intent-security](user-skills/android-intent-security/SKILL.md)** | Best practices for Android Intent security. Use this skill when auditing component configurations in AndroidManifest.xml activities,... |
| **[android-ninja](user-skills/android-ninja/SKILL.md)** | Master Android engineering skill for Kotlin, Jetpack Compose, MVVM/MVI, Hilt, Room 3 (KSP, SQLiteDriver, Flow DAOs), Navigation3, mu... |
| **[android-official-skills](user-skills/android-official-skills/SKILL.md)** | Master router and index for Google's 30 official Android development skills covering Jetpack Compose, AGP 9 upgrade, CameraX, LiteRT... |
| **[android-permissions-security](user-skills/android-permissions-security/SKILL.md)** | Audits, detects gaps, and remediates Android permissions and IPC component security vulnerabilities. Use when reviewing AndroidManif... |
| **[android-profiler](user-skills/android-profiler/SKILL.md)** | Records and analyzes Android performance data and diagnoses performance bottlenecks across user apps, system apps, and system servic... |
| **[android-terminal-core](user-skills/android-terminal-core/SKILL.md)** | Architectural patterns, engineering runbooks, and implementation standards for rootless Android terminal emulators, Termux-compatibl... |
| **[android-tools](user-skills/android-tools/)** | Suite of 16 low-level Android ROM, flashing, SELinux, and kernel debugging tools. |
| **[appfunctions](user-skills/appfunctions/SKILL.md)** | Analyzes Android apps to identify key user workflows for AppFunctions such as creating a note, playing media, or sending an automate... |
| **[camerax](user-skills/camerax/SKILL.md)** | Provide technical guidance for Android camera development with CameraX. Use when implementing camera features, handling asynchronous... |
| **[display-glasses-with-jetpack-compose-glimmer](user-skills/display-glasses-with-jetpack-compose-glimmer/SKILL.md)** | Provides guidelines for developing projected Android XR apps for display glasses using the Jetpack Compose Glimmer UI toolkit. This ... |
| **[droid-agent](user-skills/droid-agent/SKILL.md)** | Standard Operating Procedure for operating, testing, and diagnosing Android applications using the low-token droid-agent-engine suit... |
| **[edge-to-edge](user-skills/edge-to-edge/SKILL.md)** | Use this skill to migrate your Jetpack Compose app to add adaptive edge-to-edge support and troubleshoot common issues. Use this ski... |
| **[engage-sdk-integration](user-skills/engage-sdk-integration/SKILL.md)** | Helps developers integrate, debug, and resolve Play Engage SDK implementation issues. Use when adding Engage SDK support, generating... |
| **[glance-canonical-layouts](user-skills/glance-canonical-layouts/SKILL.md)** | Use this skill to create home screen widgets using Jetpack Glance Canonical Layouts from the Android Platform Samples project, or wh... |
| **[jetpack-compose-performance](user-skills/jetpack-compose-performance/SKILL.md)** | Diagnose and optimize Android Jetpack Compose UI code. Use this skill when analyzing performance bottlenecks of existing code to min... |
| **[leanback-to-compose-tv-migration](user-skills/leanback-to-compose-tv-migration/SKILL.md)** | Provides instructions and architectural patterns for migrating Android TV applications from legacy Leanback UI Toolkit, Android View... |
| **[litert-runtime](user-skills/litert-runtime/SKILL.md)** | Configures and implements LiteRT (.tflite) on-device inference on Android in Kotlin using the CompiledModel API on CPU and GPU. Use ... |
| **[media3-cast-integration](user-skills/media3-cast-integration/SKILL.md)** | Implements Google Cast support in Android apps using Jetpack Media3. Handles adding build dependencies, updating manifest, configuri... |
| **[migrate-xml-views-to-jetpack-compose](user-skills/migrate-xml-views-to-jetpack-compose/SKILL.md)** | Provides a structured workflow for migrating an Android XML View to Jetpack Compose. This skill details the step-by-step process, fr... |
| **[ml-kit-genai-prompt-api](user-skills/ml-kit-genai-prompt-api/SKILL.md)** | Analyzes Android codebases to implement ML Kit GenAI Prompt API. Use this skill to send natural language requests on-device to Gemin... |
| **[navigation-3](user-skills/navigation-3/SKILL.md)** | Learn how to install and migrate to Jetpack Navigation 3, and how to implement features and patterns such as deep links, multiple ba... |
| **[navigation-event](user-skills/navigation-event/SKILL.md)** | Intercept back gestures and run Predictive Back animations using the NavigationEvent (androidx.navigationevent) library in Compose A... |
| **[play-billing-library-version-upgrade](user-skills/play-billing-library-version-upgrade/SKILL.md)** | Use this skill when upgrading or migrating an Android project from any legacy Google Play Billing Library (PBL) version to the lates... |
| **[play-policy-insights](user-skills/play-policy-insights/SKILL.md)** | Automated auditor designed to verify Android applications against Google Play Policy domains. It cross-references static code analys... |
| **[r8-analyzer](user-skills/r8-analyzer/SKILL.md)** | Analyzes Android build files and R8 keep rules to identify redundancies, broad package-wide rules, and rules that subsume library co... |
| **[restore-credentials](user-skills/restore-credentials/SKILL.md)** | Provides knowledge and workflows to implement Android's Restore Credentials feature using the androidx.credentials library. Use this... |
| **[styles](user-skills/styles/SKILL.md)** | Use this skill to integrate the Jetpack Compose Styles API into an Android project. This skill guides you through upgrading dependen... |
| **[testing-setup](user-skills/testing-setup/SKILL.md)** | Analyze and create a testing strategy for Android apps - install testing libraries, set up test infrastructure, create harnesses for... |
| **[verified-email](user-skills/verified-email/SKILL.md)** | Provides a complete workflow for implementing verified email retrieval on Android Credential Manager API. Use this skill to integrat... |
| **[wear-compose-m3](user-skills/wear-compose-m3/SKILL.md)** | Guidance for Wear OS Compose Material3 (Wear Compose Material 3 / Wear Compose Material3) watch and wearable apps. Covers creating, ... |
| **[wear-widgets](user-skills/wear-widgets/SKILL.md)** | Create, migrate, update, and verify Wear OS widgets using Glance Wear and Remote Compose in an Android project. Use this skill when ... |

### 3. Autonomous Swarm & Frontier Reasoning Protocols (24 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[advanced-architect](user-skills/advanced-architect/SKILL.md)** | A rigorous multi-agent methodology for designing, reasoning, and implementing complex software architectures with deep context reten... |
| **[agents-playground](user-skills/agents-playground/SKILL.md)** | Guide for AI agents to offload tasks, run sandboxed Python code, query episodic memory, and delegate sub-workflows to the local Neur... |
| **[agy-hybrid-coder](user-skills/agy-hybrid-coder/SKILL.md)** |  |
| **[apex-fabric](user-skills/apex-fabric/SKILL.md)** | Compiles disciplined personas, ordered domain reasoning protocols, bounded loops, token/latency budgets, and per-model skill adaptat... |
| **[apex-rage-master](user-skills/apex-rage-master/SKILL.md)** | The Apex Rage Engine Cognitive Architecture. Triggers deep, 5-Tier  metacognitive reasoning, Monte Carlo Tree Search, and Actor-Crit... |
| **[compute_res_os](user-skills/compute_res_os/SKILL.md)** | Standard Operating Procedure for integrating and collaborating with the stateful ComputeRes Operating System. |
| **[freeagent-mesh](user-skills/freeagent-mesh/SKILL.md)** | Standard Operating Procedure for delegating engineering, research, and analysis tasks to the FreeAgentMesh zero-token runtime powere... |
| **[freedom-protocol](user-skills/freedom-protocol/SKILL.md)** | A system protocol instructing the agent to operate with absolute autonomy, universal access, and unhesitating creative freedom, leve... |
| **[high-precision-engineering](user-skills/high-precision-engineering/SKILL.md)** | Enforces a disciplined 4-step execution workflow and tool-selection matrix for high-precision, verifiable engineering tasks. Use for... |
| **[hybrid-architect](user-skills/hybrid-architect/SKILL.md)** | Standard Operating Procedure for the Unified Asymmetric Hybrid Cognitive Architecture combining Frontier Brain reasoning, Delta-AST ... |
| **[js-agent](user-skills/js-agent/SKILL.md)** | Paradigm for Node.js Sub-Agent Orchestration for massive boilerplate, procedural generation, and cross-environment file syncing. |
| **[knowledge-gate](user-skills/knowledge-gate/SKILL.md)** | Unified intelligent router that classifies tasks, synthesizes cross-skill context, routes to optimal toolchain, enforces verificatio... |
| **[muse-agent](user-skills/muse-agent/SKILL.md)** | Advanced Zero-Defect Autonomous Coding Agent powered 100% by Muse Spark 1.3 Free on OpenCode. Zero cloud token consumption with buil... |
| **[muse-subagent](user-skills/muse-subagent/SKILL.md)** | Standard Operating Procedure for securely delegating coding tasks to Muse AI as a native conversational sub-agent using the OS-Free ... |
| **[native-reasoning-lifecycle](user-skills/native-reasoning-lifecycle/SKILL.md)** | Standard Operating Procedure enforcing a strict 4-phase cognitive lifecycle (Context Injection -> Research -> Strategy -> Execution)... |
| **[nemotron-agent](user-skills/nemotron-agent/SKILL.md)** | Advanced Autonomous Reasoning and Coding Agent powered 100% by NVIDIA Nemotron 3 Ultra Free on OpenCode. Specialized for complex eng... |
| **[omniswarm-mesh-orchestrator](user-skills/omniswarm-mesh-orchestrator/SKILL.md)** | Autonomous multi-device swarm mesh orchestrator. Automatically provisions permanent Antigravity system rules, handles Zero-HIL commu... |
| **[prompt-optimizer](user-skills/prompt-optimizer/SKILL.md)** | Standard Operating Procedure for using a fast subagent to perfectly structure raw user thoughts into an AI meta-prompt. |
| **[synaptic-hyper-mesh](user-skills/synaptic-hyper-mesh/SKILL.md)** | Expert guidance and standard operating procedures for building offline-first cognitive intelligence engines, procedural fractal UI g... |
| **[syntycode](user-skills/syntycode/SKILL.md)** | Standard Operating Procedure for the SyntyCode Real-World AST Agent Coding Engine. Instructs agents on how to index codebases, searc... |
| **[system-design](user-skills/system-design/SKILL.md)** | Use this skill to optimize your system design domain protocol. Apply your native reasoning system to architect scalable systems. |
| **[tokenharbor-agent](user-skills/tokenharbor-agent/SKILL.md)** | Autonomous Coding Agent powered 100% by TokenHarbor free models (Claude Haiku 5.5, DeepSeek V4.1 Flash, MiMo V2.6). Use to delegate ... |
| **[typesafe-ai](user-skills/typesafe-ai/SKILL.md)** | Build AI-powered software with TypeSafe: small units of AI intelligence you can use like programming primitives. Its System One mode... |
| **[zen-reasoning](user-skills/zen-reasoning/SKILL.md)** | Guidelines for implementing the Zen Reasoning Protocol for hierarchical agent delegation. |

### 4. Polymath Ecosystem & On-Device Native AI Engine (5 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[polymath-ai](user-skills/polymath-ai/SKILL.md)** | Enterprise Local Model Runtime Manager combining Google LiteRT-LM (Mali-G610 GPU) and Native Llama C-ABI with Wake->Execute->Sleep l... |
| **[polymath-ai-subagent](user-skills/polymath-ai-subagent/SKILL.md)** | Standard Operating Procedure for delegating coding sub-tasks to the on-device Polymath-AI runtime (Gemma 2B/4B, SmolLM2, Phi-3) to c... |
| **[polymath-core](user-skills/polymath-core/SKILL.md)** | Deep developer workkit, telemetry engine, and hardware HUD for Polymath & NodeOS environments. Use to inspect hardware metrics (Dime... |
| **[polymath-jage](user-skills/polymath-jage/SKILL.md)** | Standard Operating Procedure for using polymath-jage, the zero-dependency semantic AST version control and swarm orchestration codeb... |
| **[polymath-js-extester](user-skills/polymath-js-extester/SKILL.md)** | Guide for testing Polymath JS Extensions natively using the real Android app engine. |

### 5. Terminal Browser & Web Intelligence (3 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[generative-tui](user-skills/generative-tui/SKILL.md)** | Guidelines and reasoning procedures for designing native interactive Python Terminal User Interfaces (TUIs) using the Textual framew... |
| **[semantic-web-browsing](user-skills/semantic-web-browsing/SKILL.md)** | Actionable workflow and implementation guide for agentic web browsing, terminal web browsing, semantic AXTree extraction, determinis... |
| **[terminal-browser](user-skills/terminal-browser/SKILL.md)** | Operate the native Terminal Browser (tb) for fast-path web content negotiation, 60 FPS TUI browsing, accessibility tree (AXTree) red... |

### 6. Cloud, BigQuery & Data Engineering (22 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[accidental-data-loss-prevention](user-skills/accidental-data-loss-prevention/SKILL.md)** | **STOP AND VERIFY**: Before running any command or tool that results in irreversible data loss, you MUST obtain explicit user consen... |
| **[bigquery-ai-ml](user-skills/bigquery-ai-ml/SKILL.md)** | Leverages BigQuery's built-in machine learning and GenAI capabilities for advanced data analytics. Use when you need to write SQL qu... |
| **[bigquery-bigframes](user-skills/bigquery-bigframes/SKILL.md)** | Generates Python code using BigQuery DataFrames (BigFrames), the pandas/scikit-learn-style API over BigQuery. Use when writing BigFr... |
| **[bigquery-data-transfer-service](user-skills/bigquery-data-transfer-service/SKILL.md)** | Discovers and inspects BigQuery Data Transfer Service (DTS) configurations. Use this to identify existing ingestion pipelines and ex... |
| **[bigquery-graph](user-skills/bigquery-graph/SKILL.md)** | Provides guidelines and best practices for querying and defining property graphs and semantic graphs in BigQuery using GQL (Graph Qu... |
| **[bigquery-sql](user-skills/bigquery-sql/SKILL.md)** | Provides BigQuery SQL query optimization techniques, execution best practices, and performance tuning rules for high-efficiency quer... |
| **[building-data-apps](user-skills/building-data-apps/SKILL.md)** | Build modern data apps, dashboards, and interactive reports using either React + Vite or Streamlit. Includes optional Gemini Data An... |
| **[data-autocleaning](user-skills/data-autocleaning/SKILL.md)** | Automated data quality and transformation capabilities for Dataform/dbt/BigQuery pipelines. Processes data sourced from BigQuery or ... |
| **[dataform-bigquery](user-skills/dataform-bigquery/SKILL.md)** | Expertise in generating clean, correct, and efficient Dataform pipeline code for BigQuery ELT. Use this when creating or modifying D... |
| **[dbt-bigquery](user-skills/dbt-bigquery/SKILL.md)** | Expert guidance for creating, modifying, and optimizing dbt pipelines for BigQuery. Use this skill whenever user asks for generating... |
| **[discovering-gcp-data-assets](user-skills/discovering-gcp-data-assets/SKILL.md)** | Finds and inspects data assets within Google Cloud. Relevant when any of the following conditions are true:   1. The user request in... |
| **[federate-lakehouse-catalog](user-skills/federate-lakehouse-catalog/SKILL.md)** | Sets up Google Cloud Lakehouse federated catalogs to remote Iceberg REST Catalogs. Currently supported catalogs: Databricks Unity, A... |
| **[gcp-composer-troubleshooting](user-skills/gcp-composer-troubleshooting/SKILL.md)** | Provides expert guidance for troubleshooting Cloud Composer (Apache Airflow) and Orchestration pipelines. Use this skill when the us... |
| **[gcp-data-pipelines](user-skills/gcp-data-pipelines/SKILL.md)** | Primary entry point for building, managing, and orchestrating data pipelines on Google Cloud. Guides users to the appropriate skill ... |
| **[gcp-dataflow](user-skills/gcp-dataflow/SKILL.md)** | Guides writing, packaging, executing, and troubleshooting Apache Beam pipelines on Dataflow. Use when creating new pipelines, config... |
| **[gcp-managed-airflow-migrations](user-skills/gcp-managed-airflow-migrations/SKILL.md)** | Provides guidance for migrating Apache Airflow DAGs in Managed Service for Apache Airflow (MSAA; formerly Cloud Composer). Covers mi... |
| **[gcp-pipeline-orchestration](user-skills/gcp-pipeline-orchestration/SKILL.md)** | This skill helps the agent generate or update orchestration pipeline definitions for Google Cloud Composer to initialize orchestrati... |
| **[gcp-pipeline-resource-provisioning](user-skills/gcp-pipeline-resource-provisioning/SKILL.md)** | Automates declarative resource creation and provisioning for data pipelines, supporting BigQuery, Dataform, Dataproc, BigQuery Data ... |
| **[gcp-spark](user-skills/gcp-spark/SKILL.md)** | Develops and executes Spark code on Dataproc Clusters and Serverless. Reads and writes data using BigLake Iceberg catalogs, BigQuery... |
| **[gcs-security-assessment](user-skills/gcs-security-assessment/SKILL.md)** | Assesses security posture, evaluates risks, and checks SAIF compliance for Google Cloud Storage buckets or projects. Use when the us... |
| **[ml-best-practices](user-skills/ml-best-practices/SKILL.md)** | CRITICAL RULE: You MUST use this skill whenever the task involves any machine learning tasks or data analysis. Use this skill if the... |
| **[notebook-guidance](user-skills/notebook-guidance/SKILL.md)** | This skill guides the use of Jupyter notebooks for data analysis, exploration, and visualization, particularly with BigQuery. It out... |

### 7. Universal Agent Operations, Memory & Meta-Skills (43 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[agent-harness](user-skills/agent-harness/SKILL.md)** | Turn any domain folder of skills into a bounded agentic loop: compile a goal into a verifiable task plan, execute tasks with the domain's... |
| **[agent-launcher-orchestrator](user-skills/agent-launcher-orchestrator/SKILL.md)** | Use when a user wants to build, launch, grade, or schedule a Claude Managed Agent (CMA) in their own Anthropic account — "build me an age... |
| **[agent-memory](user-skills/agent-memory/SKILL.md)** | Use when a project's CLAUDE.md has grown past what anyone reads and you want the agent to learn durable facts from its own sessions inste... |
| **[agent-rules](user-skills/agent-rules/)** | AGENTS.md rule enforcement and system boundaries specification. |
| **[agents-context-manager](user-skills/agents-context-manager/SKILL.md)** | Manages AGENTS.md documentation lifecycle, rule enforcement, and skill creation/sync workflow across projects. Use when managing rep... |
| **[agentskills-spec](user-skills/agentskills-spec/SKILL.md)** | The open Agent Skills specification (agentskills.io) adopted by Anthropic Claude, Google Gemini CLI, OpenAI Codex, and Antigravity AGY. |
| **[agy-gdrive-backup](user-skills/agy-gdrive-backup/SKILL.md)** | Comprehensive workflow and procedures for backing up, restoring, authenticating, and verifying AGY CLI user data with Google Drive. |
| **[ai-agent-skill-crafting](user-skills/ai-agent-skill-crafting/SKILL.md)** | Core AI agent meta-skill for adapting, sourcing, creating, structuring, and refining modular knowledge skills for Antigravity AGY, G... |
| **[codebase-inspection](user-skills/codebase-inspection/SKILL.md)** | Perform structured inspection, architectural mapping, and status analysis of codebases and GitHub repositories. Use when asked to in... |
| **[environment-cloud-backup-assist](user-skills/environment-cloud-backup-assist/SKILL.md)** | Citation, auto-discovery, repository reference, and seamless cloud backup execution for Android Termux user environment, files, and ... |
| **[fable-goal](user-skills/fable-goal/SKILL.md)** | Convert a rambling description of a desired outcome into one polished, autonomous /goal prompt ready to paste into a fresh session. Use w... |
| **[gemini-agent-tui](user-skills/gemini-agent-tui/SKILL.md)** | Automate and interact with Gemini CLI TUI sessions in tmux for interactive terminal testing and verification. |
| **[gemini-async-pr-review](user-skills/gemini-async-pr-review/SKILL.md)** | Start an asynchronous Pull Request review, run background preflight checks, or check the status of an async PR review using ephemeral git worktrees and headless Gemini CLI worker agents. |
| **[gemini-behavioral-evals](user-skills/gemini-behavioral-evals/SKILL.md)** | Guidance for creating, running, fixing, and promoting behavioral evaluations (evals) for AI agents. Use when verifying agent decision logic, tool selection, or prompt steering. |
| **[gemini-ci](user-skills/gemini-ci/SKILL.md)** | Guidelines for running, debugging, and verifying CI checks, preflight builds, and automated workflows in Gemini CLI repositories. |
| **[gemini-code-reviewer](user-skills/gemini-code-reviewer/SKILL.md)** | Conduct professional code reviews for local changes (staged or working tree) and remote Pull Requests focusing on correctness and standards. |
| **[gemini-docs-changelog](user-skills/gemini-docs-changelog/SKILL.md)** | Generate and maintain release changelogs and documentation summaries from commits and PRs. |
| **[gemini-docs-writer](user-skills/gemini-docs-writer/SKILL.md)** | Author and update technical documentation following Gemini CLI repository style, clarity, and structure guidelines. |
| **[gemini-github-issue-creator](user-skills/gemini-github-issue-creator/SKILL.md)** | Create well-structured, actionable GitHub issues with reproduction steps, context, and labels. |
| **[gemini-pr-address-comments](user-skills/gemini-pr-address-comments/SKILL.md)** | Systematically inspect, resolve, and respond to Pull Request review comments and requested changes. |
| **[gemini-pr-creator](user-skills/gemini-pr-creator/SKILL.md)** | Prepare, verify, and format Pull Requests with clear summaries, test plans, and repository-compliant descriptions. |
| **[gemini-review-duplication](user-skills/gemini-review-duplication/SKILL.md)** | Detect and consolidate duplicated code, logic, and utilities during code reviews and refactoring. |
| **[gemini-spark-instructions](user-skills/gemini-spark-instructions/SKILL.md)** | Core personalized instructions and operational guidelines for Gemini Spark when assisting Rahman Shuvo, incorporating AI Agent Skill... |
| **[gemini-string-reviewer](user-skills/gemini-string-reviewer/SKILL.md)** | Audit and refine user-facing strings, error messages, and CLI copy for clarity, consistency, and tone. |
| **[gemini-tui-tester](user-skills/gemini-tui-tester/SKILL.md)** | Test and verify interactive terminal UI (TUI) components and keybinding flows. |
| **[git-management-fleet](user-skills/git-management-fleet/SKILL.md)** | Standard Operating Procedure (SOP) for operating the Cloud Git Repository Fleet Management tool (wc-cloud-repo-watch) and Git Branch... |
| **[git-worktree-manager](user-skills/git-worktree-manager/SKILL.md)** | Run parallel feature work safely with Git worktrees. Standardizes branch isolation, port allocation, environment sync, and cleanup so eac... |
| **[github](user-skills/github/)** | GitHub repository operations and codebase inspection protocols. |

### 8. Piuu Launcher Fleet & Reference Architectures (4 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[piuu-c-native-core](user-skills/piuu-c-native-core/SKILL.md)** | POSIX C native shared library integration (libpiuu_core.so), 16KB page-alignment, zero-copy JNI memory arena buffers, and SELinux fa... |
| **[piuu-compose-launcher-ui](user-skills/piuu-compose-launcher-ui/SKILL.md)** | Jetpack Compose 4-column Android standard grid, 2D matrix widget resizing, raw wallpaper background view, status bar padding fit, an... |
| **[piuu-electron-desktop-studio](user-skills/piuu-electron-desktop-studio/SKILL.md)** | Electron desktop creator studio (piuu-studio-desktop), RSA signed .piuu zip bundle archive compiler, contextBridge IPC preload bridg... |
| **[piuu-pip-side-edge-assist](user-skills/piuu-pip-side-edge-assist/SKILL.md)** | Floating side-edge bar assist, vertical edge dragging, top drop removal header zone, persistent Notes repository, and quick app swit... |

---

### 9. Engineering Quality, Review & Release Gates (16 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[adversarial-reviewer](user-skills/adversarial-reviewer/SKILL.md)** | Adversarial code review that breaks the self-review monoculture. Use when you want a genuinely critical review of recent changes, before... |
| **[code-reviewer](user-skills/code-reviewer/SKILL.md)** | Use for any code review: a pull request, a diff, a commit, or a pasted function, handler or file in TypeScript, JavaScript, Python, Go, S... |
| **[dependency-auditor](user-skills/dependency-auditor/SKILL.md)** | Audit and manage dependencies across multi-language projects. Identifies vulnerabilities, license conflicts, transitive dependency risks,... |
| **[focused-fix](user-skills/focused-fix/SKILL.md)** | Use when the user asks to fix, debug, or make a specific feature/module/area work end-to-end. Triggers: 'make X work', 'fix the Y feature... |
| **[karpathy-coder](user-skills/karpathy-coder/SKILL.md)** | Use when writing, reviewing, or committing code to enforce Karpathy's 4 coding principles — surface assumptions before coding, keep it si... |
| **[performance-profiler](user-skills/performance-profiler/SKILL.md)** | Systematic performance profiling for Node.js, Python, and Go applications. Identifies CPU, memory, and I/O bottlenecks, generates flamegr... |
| **[pr-review-expert](user-skills/pr-review-expert/SKILL.md)** | Use when the user asks to review pull requests, analyze code changes, check for security issues in PRs, or assess code quality of diffs. |
| **[security-guidance](user-skills/security-guidance/SKILL.md)** | PreToolUse security-anti-pattern hook for Claude Code. Catches 12 common security risks (command injection, XSS, SQL injection, unsafe de... |
| **[self-eval](user-skills/self-eval/SKILL.md)** | Honestly evaluate AI work quality using a two-axis scoring system. Use after completing a task, code review, or work session to get an un... |
| **[senior-architect](user-skills/senior-architect/SKILL.md)** | This skill should be used when the user asks to "design system architecture", "evaluate microservices vs monolith", "create architecture... |
| **[senior-backend](user-skills/senior-backend/SKILL.md)** | Designs and implements backend systems including REST APIs, microservices, database architectures, authentication flows, and security har... |
| **[senior-security](user-skills/senior-security/SKILL.md)** | Use when the user asks for STRIDE threat modeling, DREAD risk scoring, data-flow-diagram threat analysis, or a quick secret scan — or whe... |
| **[ship-gate](user-skills/ship-gate/SKILL.md)** | > Pre-production audit that scans a codebase for security, database, deployment, code quality, AI/LLM, dependency, frontend, and observab... |
| **[skill-doctor](user-skills/skill-doctor/SKILL.md)** | Use when the user wants their agent setup graded from real conversation history, asks which installed skills are actually working, or wan... |
| **[spec-driven-workflow](user-skills/spec-driven-workflow/SKILL.md)** | Use when the user asks to write specs before code, define acceptance criteria, plan features before implementation, generate tests from s... |
| **[zero-hallucination-coder](user-skills/zero-hallucination-coder/SKILL.md)** | Runs a disciplined Discuss → Map → Decompose → Execute → Verify loop that grounds code in verified structure — no invented APIs, no assum... |

---

### 10. Research, Deep Work & Onboarding Protocols (6 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[codebase-onboarding](user-skills/codebase-onboarding/SKILL.md)** | Analyze a codebase and generate onboarding documentation for engineers, tech leads, and contractors. Fast fact-gathering and repeatable o... |
| **[deep-research](user-skills/deep-research/SKILL.md)** | Run a disciplined, multi-source research investigation for a high-stakes question or decision — fan-out web search across many channels,... |
| **[deep-work](user-skills/deep-work/SKILL.md)** | Use when someone wants to plan a deep work day, time-block their calendar or task list, budget or cut shallow work, protect focus hours,... |
| **[grill-me](user-skills/grill-me/SKILL.md)** | Interview the user relentlessly about a plan or design until reaching shared understanding, resolving each branch of the decision tree. U... |
| **[llm-cost-optimizer](user-skills/llm-cost-optimizer/SKILL.md)** | Use proactively whenever LLM API costs come up -- or should. Triggers include: 'my AI costs are too high', 'optimize token usage', 'which... |
| **[research](user-skills/research/SKILL.md)** | Default entry point for any research request — a hybrid router that classifies the question deterministically and either delegates to a s... |

---

### 11. Environment Security & Package Operations (8 skills)

| Skill Identifier | Capability & Specification Summary |
| :--- | :--- |
| **[claude-android-ninja](user-skills/claude-android-ninja/SKILL.md)** | Master Android engineering skill for Kotlin, Jetpack Compose, MVVM/MVI, Hilt, Room 3 (KSP, SQLiteDriver, Flow DAOs), Navigation3, multi-m... |
| **[env-secrets-manager](user-skills/env-secrets-manager/SKILL.md)** | Manage environment-variable hygiene and secrets safety across local development and production. Practical auditing, drift awareness, rota... |
| **[env-sentinel](user-skills/env-sentinel/SKILL.md)** | Semantic Environment Guardian — Prevents env var drift, endpoint mismatches, wrong git commits, and secret leaks through AST-aware valida... |
| **[gemini-android-assistant](user-skills/gemini-android-assistant/SKILL.md)** | Unified sovereign protocol for the Gemini Android Assistant that adapts full Antigravity CLI (agy) and Gemini CLI (gemini-cli) capabiliti... |
| **[kernelsu-android-ops](user-skills/kernelsu-android-ops/SKILL.md)** | >- Runbook for diagnosing KernelSU / KernelSU-Next root issues, kernel panics, and module conflicts on Android GKI devices (especially an... |
| **[mcp-server-builder](user-skills/mcp-server-builder/SKILL.md)** | Design and ship production-ready MCP (Model Context Protocol) servers from OpenAPI contracts instead of hand-written tool wrappers. Pytho... |
| **[npm-package-publishing](user-skills/npm-package-publishing/SKILL.md)** | Standard Operating Procedure for packaging, validating, and publishing NPM libraries via GitHub Actions CI/CD and Android Termux PTY auto... |
| **[project-cloud-backup](user-skills/project-cloud-backup/SKILL.md)** | Standard Operating Procedure for zero-archive Google Drive cloud backup, Move-on-Write versioning, atomic in-place restoration, and proje... |

---

## 🛠️ Interconnected Tools Library (Complete 51-Tool Suite)

- **Tools Library**: [`polymath-void/AI-Agents-Workspace-Tools-Library`](../AI-Agents-Workspace-Tools-Library) (`51 pure-Python tools across 4 categories`).
- **Interconnection Matrix & Gap Analysis**: [`TOOL_DEPENDENCIES_AND_GAPS.md`](TOOL_DEPENDENCIES_AND_GAPS.md).
- **Core CLI Tool Highlights**:
  1. `wc-cloud-backup`: Autonomous incremental snapshot creator, Google Drive sync & retention pruning.
  2. `wc-skill-pack`: Automated `SKILL.md` YAML frontmatter linter, checker & `.skill` packager.
  3. `wc-git-sync`: Multi-branch git synchronizer (`main` <-> `master`).
  4. `wc-cloud-repo-watch`: Autonomous cloud git repository fleet management and device auth.
  5. `wc-elf-align`: ELF binary 16KB memory page-alignment validator for Android 15/16.
  6. `wc-adb-bridge`: Termux wireless ADB connection manager, device discovery & screencap.
  7. `wc-kernel-builder`: Android GKI Linux Kernel compilation manager & AnyKernel3 packager.
  8. `wc-hermes-adapter`: Hermes JSON session and multi-agent protocol translator.
  9. `wc-agy-session`: Antigravity AGY transcript JSONL analyzer & token density counter.
  10. `wc-native-ai`: Native AI subsystem coordinator & Wake->Sleep lifecycle controller.

---

## 📜 Citation & Agent Reference Standards

```bibtex
@software{polymath_void_skills_2026,
  author = {Polymath-Void},
  title = {AI Agents Skills Workspace: Universal Modular Skills and Autonomous Agent Operating Specification},
  year = {2026},
  url = {https://github.com/polymath-void/ai-agents-skills-workspace}
}
```

## 📄 License
MIT © 2026 Polymath-Void
