# Engineering Workflow Matrix

| Dimension | Specialized Tool Strategy | Broad/Generic Tool Strategy |
| :--- | :--- | :--- |
| **Inspection** | Fast, targeted reads with line-level bounds | Shell grep/cat (risk of massive stdout dumps) |
| **Modification** | Surgical AST/chunk replacements | Shell scripts/echo (risk of formatting corruption) |
| **Verification** | Read verification of specific lines | Build commands, test runners, git diff audits |
| **Cognitive Load** | Minimal (structured) | Higher (requires parsing) |

## The 4-Step Execution Workflow

1.  **Discovery & Navigation**: Map exact locations with `list_directory` / `grep_search`.
2.  **Context Ingestion**: Isolate with `view_file` using precise line ranges.
3.  **Surgical Mutation**: Apply atomic changes with `replace` / `multi_replace`.
4.  **Integration & Validation**: Use `run_shell_command` ONLY for project-level actions (builds, CI/CD, tests).
