---
name: project-cloud-backup
description: Standard Operating Procedure for zero-archive Google Drive cloud backup, Move-on-Write versioning, atomic in-place restoration, and project.meta.json lifecycle management using pcloud and restore.
---

# Project Cloud Backup & Restoration Skill (`pcloud` / `restore`)

## Overview
This skill provides operational standards for interacting with **`pcloud`** (the zero-archive Google Drive cloud sync engine) and **`restore`** (the context-aware atomic restore CLI).

---

## 1. Quick Command Reference

| Command | Action |
|---|---|
| `pcloud auth login` | Interactive Google OAuth2 Device flow login with mobile browser & clipboard |
| `pcloud auth status` | Check Google Drive authentication status & token expiration |
| `pcloud auth logout` | Clear local tokens |
| `pcloud list` | List all cloud-backed-up projects from single-GET `fleet_index.json` |
| `pcloud list --json` | Machine-readable JSON output for agent parsing |
| `pcloud sync <project-name>` | Sync specific project directory incrementally to Google Drive |
| `pcloud sync --all` | Sync all discovered projects and workspace configurations |
| `cd ~/Projects/<name> && restore` | In-place restore of the current project from cloud |
| `pcloud restore <name> [--version vNNNN]` | Global restore of a project or specific historical version |
| `pcloud rollback [name]` | Instantly undo the last restore using uncompressed rollback journal |
| `pcloud versions <name>` | View historical snapshots and git commits for a project |
| `pcloud meta init <path>` | Generate or refresh standardized `project.meta.json` |
| `pcloud schedule status` | Query Android `termux-job-scheduler` nightly Wi-Fi job status |
| `pcloud config show` | View workspace settings (Drive root, hours, thermal limits, retention) |
| `pcloud config set <k> <v>` | Modify workspace setting (e.g. `keep_versions 20`, `thermal_limit_celsius 42`) |
| `pcloud ignore list` | List active ignore patterns for the current project |
| `pcloud ignore add <pat>` | Add manual ignore pattern or dir (e.g. `temp/` or `*.data`) to project |
| `pcloud ignore remove <pat>` | Remove ignore pattern from project |
| `pcloud ignore list --global` | View global ignore directories and file patterns |
| `pcloud ignore add <pat> --global` | Add global ignore pattern across all projects in the workspace |

---

## 2. Invariants & Rules

1. **Never Compress**: Do not produce `.tar`, `.tar.gz`, or `.zip` files. Codebase trees are mirrored raw on Google Drive under `/Polymath_Projects_Cloud/projects/<slug>/current/`.
2. **Mandatory Metadata**: Any newly created project under `~/Projects/<slug>/` MUST have a valid `project.meta.json` created immediately:
   ```bash
   pcloud meta init ~/Projects/<new-project-slug>
   ```
3. **Safe Restoration**: Restoring a project never touches or removes local `.git/` or `.env*` files.
4. **Targeted Execution**: Avoid unbounded directory walks. `pcloud` automatically prunes `node_modules`, `.venv`, `.gradle`, `build/`, and caches.

---

## 3. Configuration & Multi-Tier Ignore Architecture

`pcloud` features a 3-tier ignore hierarchy:
1. **Global Ignore** (`~/.pcloud/config/settings.json`): Patterns configured via `pcloud ignore add <pattern> --global` apply to every project in the workspace.
2. **Project File Ignore** (`<project>/.pcloudignore`): Gitignore-style patterns for project-specific temporary or generated directories and files (`pcloud ignore add <pattern>`).
3. **Project Metadata Ignore** (`<project>/project.meta.json`): Declared under `"backup": {"extra_ignore": [...]}`.

Markdown files (`*.md`, `*.mdx`) and `project.meta.json` are **strictly protected** and will never be pruned by ignore patterns.

