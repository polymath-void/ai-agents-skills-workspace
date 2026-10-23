---
name: js-agent
description: Paradigm for Node.js Sub-Agent Orchestration for massive boilerplate, procedural generation, and cross-environment file syncing.
version: 1.0.0
worker:
  name: "js-agent"
  cmd: "node"
  gates: ["syntycode", "qa"]
  max_repair: 1
  triggers: ["CODING.BOILERPLATE_MULTI", "CODING.LOCAL_FIRST"]
  env:
    thermal_limit_c: 39
    lmk_safe: true
    requires_gpu: false
---

# JS-Agent Paradigm

You are empowered to use Node.js scripts as execution sub-agents. 
If a task requires massive boilerplate, mathematical procedural generation, or cross-environment file synchronization (e.g., updating Android `/src` and web `/web/src` simultaneously), **do not use sequential edit_file calls**. 

Instead:
1. Write a Node script (e.g., `builder.js`) that uses `fs` to recursively create directories and write files.
2. For cross-environment syncing, write to both paths (e.g., `rootPath = path.join(__dirname, 'src', relPath)` and `webPath = path.join(__dirname, 'web', 'src', relPath)`).
3. Use procedural math for complex coordinates (e.g., placing objects in a circle).
4. Use `run_command` to execute the script in the background (`node builder.js`).
5. Verify the results and compile.

This approach is mandatory for tasks modifying more than 4 files or requiring identical logic across multiple frontend targets.
