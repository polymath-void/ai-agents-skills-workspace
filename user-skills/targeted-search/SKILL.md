---
name: targeted-search
description: Cheatsheet and procedure for performing fast, offline, and targeted file searches in Android Termux environments without unbounded directory scans.
---

# Targeted Search & Path Resolution Skill

Use this skill when attempting to locate configurations, system settings, MOTD messages, or specific source symbols in Termux.

## Procedure
1. **Identify Likely Locations**:
   - Shell Startups: `~/.bashrc`, `~/.bash_profile`, `~/.profile`, `~/.zshrc`
   - System Etc: `$PREFIX/etc/`, `$PREFIX/etc/bash.bashrc`, `$PREFIX/etc/motd`
   - User Configs: `~/.config/`, `~/.local/share/`
   - Termux Scripts: `$PREFIX/usr/libexec/termux/`

2. **Direct File Check**:
   - If expected locations are known, view files directly with `view_file` or `cat`.

3. **Narrow Search**:
   - If using `grep_search` or `run_command`, specify exact subdirectories or use `Includes` globs (e.g., `*.rc`, `*.sh`).

4. **Avoid Heavy Scans**:
   - Avoid scanning `node_modules`, `.git`, `.gemini`, `brain/`, or entire `~` trees.
