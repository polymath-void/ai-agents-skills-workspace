---
name: gemini-async-pr-review
description: Start an asynchronous Pull Request review, run background preflight checks, or check the status of an async PR review using ephemeral git worktrees and headless Gemini CLI worker agents.
license: Apache-2.0
metadata:
  source: https://github.com/google-gemini/gemini-cli/tree/main/.gemini/skills/async-pr-review
---

# Gemini Async PR Review (`gemini-async-pr-review`)

This skill implements the **Agentic Asynchronous Pattern** from `google-gemini/gemini-cli` for reviewing Pull Requests without blocking the main interactive session or polluting the primary git working tree.

## Architecture & Design Principles

1. **Native Background Shells vs. Headless Inference**:
   Standard background shell jobs cannot perform LLM inference on their own. To run AI-driven code reviews and test plans asynchronously, background scripts invoke `gemini -p` headlessly to offload evaluation to independent worker agents.
2. **Dynamic Git Scoping**:
   Scripts resolve the repository root dynamically via `git rev-parse --show-toplevel` rather than hardcoding paths.
3. **Ephemeral Git Worktrees**:
   Instead of checking out PR branches in the active workspace, temporary worktrees are provisioned in `.gemini/tmp/async-reviews/pr-<number>` to prevent git lock conflicts.
4. **Structured Agentic Evaluation**:
   Status scripts emit machine-readable status (`STATUS: IN_PROGRESS` or `STATUS: COMPLETE` + `LOG_DIR`) so the main agent can synthesize `final-assessment.md`, `review.md`, `pr-diff.diff`, and test logs.

## Workflow

### 1. Start an Async Review
1. Confirm the target PR number (`<PR_NUMBER>`).
2. Run the background review runner with `is_background: true` (or `&` with redirected stdio):
   ```bash
   .gemini/skills/async-pr-review/scripts/async-review.sh <PR_NUMBER>
   ```
3. Confirm to the user that the background review job has started.

### 2. Check Review Status & Synthesize
1. Run the status checker:
   ```bash
   .gemini/skills/async-pr-review/scripts/check-async-review.sh <PR_NUMBER>
   ```
2. Parse the status output:
   - **`STATUS: IN_PROGRESS`**: Report which background stages are still running.
   - **`STATUS: COMPLETE`**: Read `final-assessment.md`, `review.md`, `pr-diff.diff`, and test logs from `LOG_DIR`, then provide a concise merge/approve recommendation.

## Policy Configuration

See [`policy.toml`](policy.toml) for the declarative tool-execution allowlist governing background PR review actions.
