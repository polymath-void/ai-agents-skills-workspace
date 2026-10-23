def format_muse_prompt(raw_instruction: str, workspace_path: str) -> str:
    return f"""SYSTEM Envelope:
role: agentic coding model, 1M ctx
Environment: Termux aarch64
Framework: NodeOS mandatory
Rules: No Mocks, No unbounded searches

USER Envelope:
- Objective: {raw_instruction}
- Constraints: Termux LMK limits, single-thread only. No-remove-to-fix.
"""
