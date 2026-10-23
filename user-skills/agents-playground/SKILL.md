---
name: agents-playground
description: Guide for AI agents to offload tasks, run sandboxed Python code, query episodic memory, and delegate sub-workflows to the local Neural Agent Swarm Playground.
---

# Agent Skill: Neural Agent Swarm Playground

This skill instructs AI agents on how to leverage the **Neural Agent Swarm Playground** (`agents-playground`) to expand their capabilities, offload heavy computations, query persistent episodic memory, and delegate sub-tasks to specialized swarm actors.

---

## 🏛️ 8-Pillar System Architecture

The Playground is an advanced 8-Pillar local swarm engine integrated with AGY-NodeOS and EventBus, running at:
- **Playground API / UI**: `http://127.0.0.1:5000`
- **P2P Mesh Network**: `127.0.0.1:8989`
- **CLI Tool**: `/data/data/com.termux/files/home/Projects/local/agents-playground/src/cli.py`
- **Database / Memory**: SQLite (`memory.db`) & `EpisodicMemory` graph.
- **NodeOS / EventBus**: Powered by AGY-NodeOS for dynamic symbol caching and EventBus for asynchronous Pub/Sub decoupling.

### Available Swarm Actors
1. 💻 **`CodeExecutorActor`**: Runs isolated Python code snippets and captures execution stdout/stderr.
2. 🧠 **`LogicReasoningActor`**: Solves multi-step logic queries with evolving prompt strategies (`PromptMutator`).
3. 🌐 **`NetworkPeerActor`**: Manages P2P mesh relays and broadcasts across nodes.
4. 🛠️ **`WebScraperActor`**: Fetches and parses external web content using `BeautifulSoup`.
5. 👑 **`OrchestratorActor`**: Coordinates multi-agent subtasks across the swarm.
6. 📋 **`PlannerActor`**: Breaks down complex user goals into step-by-step heuristic plans.
7. 🕵️ **`CriticActor`**: Adversarially evaluates outputs against constraints and calculates strict approval statuses.
8. 🛡️ **`JageASTGuard`**: Manages codebase safety by parsing ASTs and blocking dangerous module execution using `polymath-jage`.

---

## 🚀 How AI Agents Can Take Advantage of This System

As an AI agent, you can delegate tasks to the Swarm Playground whenever you need to:

### 1. Offload Heavy or Untrusted Python Code Execution
Instead of executing complex calculations in your own context, delegate the script to the `CodeExecutorActor`:
```bash
python3 /data/data/com.termux/files/home/Projects/local/agents-playground/src/cli.py code \
  --snippet "import math; print([math.factorial(i) for i in range(1, 10)])"
```

### 2. Query Long-Term Episodic Memory Across Sessions
If you need to recall past experiment results, keyword associations, or swarm logs:
```bash
python3 /data/data/com.termux/files/home/Projects/local/agents-playground/src/cli.py search \
  --query "quantum"
```
Or via HTTP:
```bash
curl -s "http://127.0.0.1:5000/api/search?q=quantum"
```

### 3. Offload Web Research & Summarization
Delegate web retrieval to the `WebScraperActor` without cluttering your conversation tokens:
```bash
python3 /data/data/com.termux/files/home/Projects/local/agents-playground/src/cli.py web \
  --url "https://en.wikipedia.org/wiki/Artificial_intelligence"
```

### 4. Leverage Evolving Prompt Mutation for Reasoning
Delegate hard logic or problem formulation to `LogicReasoningActor` to take advantage of `PromptMutator`'s evolutionary synonym/crossover algorithm:
```bash
python3 /data/data/com.termux/files/home/Projects/local/agents-playground/src/cli.py reason \
  --query "Derive optimal multi-agent consensus strategy."
```

### 5. Broadcast P2P Messages Across Local Mesh Nodes
Send real-time JSON packets across local mesh peers:
```bash
python3 /data/data/com.termux/files/home/Projects/local/agents-playground/src/cli.py mesh \
  --msg "Agent Checkpoint Alpha Completed"
```

---

## 📡 REST API Quick Reference

If Python CLI is unavailable, use direct HTTP requests:

| Endpoint | Method | Payload | Description |
| :--- | :--- | :--- | :--- |
| `/api/dispatch` | `POST` | `{"type": "code", "code": "..."}` | Run Python snippet |
| `/api/dispatch` | `POST` | `{"type": "reasoning", "query": "..."}` | Run prompt reasoning |
| `/api/dispatch` | `POST` | `{"type": "web", "url": "..."}` | Scrape & summarize web page |
| `/api/dispatch` | `POST` | `{"type": "mesh", "msg": "..."}` | Broadcast mesh packet |
| `/api/actors` | `GET` | None | Get live state of all Swarm Actors |
| `/api/memory` | `GET` | None | Fetch latest 50 memory events |
| `/api/search` | `GET` | `?q=<keyword>` | Query episodic memory graph |
