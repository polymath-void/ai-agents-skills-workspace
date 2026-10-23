---
name: native_ai_orchestration
description: >-
  Standard Operating Procedure (SOP) for managing, debugging, and maintaining the Native AI Engine, WASM Bridge, and Magisk Overlays.
---

# Skill: Native AI Orchestration

This skill provides the runbook for maintaining the custom WASM ➔ C++ AI Engine pipeline.

## 1. Checking Daemon Status
To check if the Native AI Engine is running properly or sleeping:
```bash
su -c "ps -A | grep native_ai_engine"
```
If it is running during an idle state, it is violating the Wake->Sleep protocol and must be terminated immediately.

## 2. Managing the Magisk Module Overlay
The engine is injected via OverlayFS through Magisk.
- Location: `/data/adb/modules/native_ai_engine/`
- To disable the engine entirely (in case of a bootloop or error):
  ```bash
  su -c "touch /data/adb/modules/native_ai_engine/disable"
  ```
- After altering the C++ binary, you MUST copy it directly into `/data/adb/modules/native_ai_engine/system/bin/` and restart the Android service.

## 3. Invoking the Python Brain
The Python logic layer resides in `~/Projects/native-ai/python_agent/main.py`.
It utilizes the `wasmtime-py` wrapper. Ensure the WASM module (`agent_core.wasm`) is always compiled with `opt-level="z"` to keep the C-ABI memory boundaries secure.

## 4. Subagent Swarm Execution
When rebuilding the engine, always spawn `invoke_subagent` using the 4-tier model:
- `Native Engineer` (C++/NDK)
- `WASM Architect` (Rust wasm32)
- `Python Orchestrator` (Logic & IPC)
- `System Admin` (Root & Magisk deployment)
