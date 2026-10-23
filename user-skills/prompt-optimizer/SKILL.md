---
name: prompt-optimizer
description: Standard Operating Procedure for using a fast subagent to perfectly structure raw user thoughts into an AI meta-prompt.
---

# Prompt Optimizer Skill

When a user provides unstructured thoughts, ideas, or a messy prompt and asks you to optimize or format it for AI consumption, you MUST NOT use a python script. Instead, use your native subagent architecture.

## Execution Protocol
1. Use the `invoke_subagent` tool.
2. Set the `Model` argument to `flash` for ultra-low latency.
3. Set the `Role` to `Prompt Optimizer`.
4. Pass the user's raw text as the `Prompt`, instructing the subagent to structure it with expert constraints, bullet points, and clean formatting.
5. Wait for the subagent to return the optimized prompt, and then present it to the user.
