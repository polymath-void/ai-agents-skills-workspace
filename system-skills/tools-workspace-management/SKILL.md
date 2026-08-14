---
name: tools-workspace-management
description: Master protocol for adding, categorizing, and generating documentation for new agent tools in the AI-Agents-Workspace-Tools-Library repository.
---

# 🛠️ Tools Workspace Management Skill (`tools-workspace-management`)

This skill defines the strict procedure for contributing new executable tools or reorganizing existing ones in the `AI-Agents-Workspace-Tools-Library` repository.

## 🎯 1. The Tool Onboarding Workflow

When you need to add a new tool or fix an uncategorized tool, always follow this pipeline:

1. **Place Executable**: Add the script to `bin/`
2. **Make Executable**: Run `chmod +x` and `termux-fix-shebang`
3. **Register Tool**: Add JSON metadata to `lib/registry.py`
4. **Generate Docs**: Run the automated documentation generator
5. **Commit**: Sync with the Git repository

---

## ⚡ 2. Step-by-Step Execution

### Step 1 & 2: Executable Placement & Shebang Fix
Place the tool directly in the `bin/` directory and ensure it has Termux-compatible executable permissions:

```bash
cd $HOME/Workspace/AI-Agents-Workspace-Tools-Library
chmod +x bin/wc-new-tool
termux-fix-shebang bin/wc-new-tool
```

### Step 3: Tool Catalog Registration
Open `lib/registry.py` and add the tool's metadata to the `TOOLS_CATALOG` list. Use an existing category (e.g., `Git & CI/CD`, `JSON & Data Processing`, `Multi-Tasking & Workflows`, `Agent Loop & Autonomy`):

```python
    {
        "name": "wc-new-tool",
        "category": "Git & CI/CD",
        "description": "Clear 1-2 sentence description of what the tool does.",
        "usage": "wc-new-tool [--json] [target]",
        "examples": [
            "wc-new-tool --status",
            "wc-new-tool --json my-target"
        ]
    }
```

### Step 4: Documentation Generation
**Crucial Step**: You must regenerate the markdown documentation so the new tool is indexed for other agents.

```bash
cd $HOME/Workspace/AI-Agents-Workspace-Tools-Library
python3 scripts/gen_tool_docs.py
```
*This will automatically generate/update `docs/tools/wc-new-tool.md`.*

---

## 🏗️ 3. Repository Categories Structure
The library relies on `lib/registry.py` to logically group tools, while actual offline organization happens dynamically or via the `categories/` folders for workflows:
- `01_json_data`
- `02_workflow_swarm`
- `03_code_refactoring`
- `04_system_runtime`

Never leave a script in `bin/` without an entry in `lib/registry.py`!
