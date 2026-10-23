#!/usr/bin/env python3
"""
organize_skills.py - Autonomous skill organization, synchronization, and linter for ai-agents-skills-workspace.
"""

import os
import sys
import shutil
import argparse
from pathlib import Path

SYSTEM_SKILL_NAMES = {
    'android-kernel-build', 'antigravity-support', 'phone-ssh-connect', 'skill-creator',
    'termux-environment', 'tools-workspace-management', 'agy-customizations',
    'agy-nodeos-installer', 'antigravity_guide', 'automation', 'migrate-workflows',
    'native_ai_orchestration', 'permissioned-github', 'plugin', 'qa-analyzer',
    'run-workflow', 'safe-filesystem', 'ui-plugin-navigation', 'skill-repair',
    'init', 'enforcing-resource-attribution', 'gcloud-auth-verification',
    'managing-python-dependencies', 'generative_ui'
}

DEFAULT_RUNTIME_SOURCES = [
    Path('~/.gemini/skills').expanduser(),
    Path('~/.gemini/config/skills').expanduser(),
    Path('~/.gemini/config/plugins/android-skills/skills').expanduser(),
    Path('~/.gemini/config/plugins/apex/skills').expanduser(),
    Path('~/.gemini/config/plugins/carbon_copy_agent/skills').expanduser(),
    Path('~/.gemini/antigravity-cli/skills').expanduser(),
    Path('~/.gemini/antigravity-cli/builtin/skills').expanduser(),
    Path('~/Projects/.agents/skills').expanduser(),
    Path('~/agent/.agents/skills').expanduser(),
]

def ignore_patterns(path, names):
    return [n for n in names if n in {'.git', '__pycache__', 'node_modules', '.DS_Store'} or n.endswith('.pyc')]

def sync_from_runtime(base_path):
    base = Path(base_path).resolve()
    system_dest = base / "system-skills"
    user_dest = base / "user-skills"
    system_dest.mkdir(parents=True, exist_ok=True)
    user_dest.mkdir(parents=True, exist_ok=True)

    synced = 0
    for src in DEFAULT_RUNTIME_SOURCES:
        if not src.exists():
            continue
        for p in src.rglob("SKILL.md"):
            skill_dir = p.parent
            if '.git' in str(skill_dir) or 'node_modules' in str(skill_dir):
                continue
            name = skill_dir.name
            if name in SYSTEM_SKILL_NAMES or 'builtin' in str(src):
                target = system_dest / name
            else:
                target = user_dest / name

            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(skill_dir, target, ignore=ignore_patterns)
            synced += 1
            print(f"Synced [{target.parent.name}]: {name}")

    print(f"\n✅ Total synchronized skills from runtime: {synced}")

def organize_loose_skills(base_path):
    base = Path(base_path).resolve()
    system_skills = base / "system-skills"
    user_skills = base / "user-skills"
    
    system_skills.mkdir(parents=True, exist_ok=True)
    user_skills.mkdir(parents=True, exist_ok=True)

    for item in base.iterdir():
        if item.is_dir() and item.name not in ["system-skills", "user-skills", ".git", ".github", "skills"]:
            if (item / "SKILL.md").exists():
                print(f"Organizing loose skill: {item.name}")
                if item.name in SYSTEM_SKILL_NAMES or "system" in item.name.lower() or "builtin" in item.name.lower():
                    dest = system_skills / item.name
                else:
                    dest = user_skills / item.name
                
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.move(str(item), str(dest))
                print(f"Moved to: {dest}")

def audit_skills(base_path):
    base = Path(base_path).resolve()
    total = 0
    valid = 0
    warnings = []
    
    for group in ["system-skills", "user-skills"]:
        grp_dir = base / group
        if not grp_dir.exists():
            continue
        for d in sorted(grp_dir.iterdir()):
            if d.is_dir():
                total += 1
                skill_file = d / "SKILL.md"
                if skill_file.exists():
                    valid += 1
                else:
                    # check for multi-skill packages (hermes, android-tools)
                    nested = list(d.rglob("SKILL.md"))
                    if nested:
                        valid += 1
                    else:
                        warnings.append(f"{group}/{d.name} is missing SKILL.md")

    print(f"Audit Summary: {valid}/{total} valid skill packages. Warnings: {len(warnings)}")
    for w in warnings:
        print(f"  ⚠️ {w}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Organize and sync AI Agent skills")
    parser.add_argument("--sync", action="store_true", help="Sync skills from active runtime directories")
    parser.add_argument("--audit", action="store_true", help="Audit skill completeness")
    args = parser.parse_args()

    current_dir = os.path.dirname(os.path.abspath(__file__))
    if args.sync:
        sync_from_runtime(current_dir)
    organize_loose_skills(current_dir)
    if args.audit or not args.sync:
        audit_skills(current_dir)
