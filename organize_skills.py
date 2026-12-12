#!/usr/bin/env python3
"""
organize_skills.py - Autonomous skill organization, synchronization, and linter for ai-agents-skills-workspace.
"""

import os
import re
import json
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

def parse_frontmatter(skill_file):
    """Minimal YAML frontmatter reader for SKILL.md (name/description/version)."""
    meta = {}
    try:
        text = skill_file.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return meta
    if not text.startswith("---"):
        return meta
    end = text.find("\n---", 3)
    if end == -1:
        return meta
    key = None
    for line in text[3:end].splitlines():
        if not line.strip():
            continue
        if line[:1] in " \t" and key:
            meta[key] = (meta[key] + " " + line.strip()).strip()
            continue
        if ":" in line:
            k, v = line.split(":", 1)
            key = k.strip().lower()
            meta[key] = v.strip().strip("\"'")
    return meta


def build_registry(base_path, merge_source=None):
    """Write registry.json: repo-relative skill register (no absolute paths, no symlink targets)."""
    base = Path(base_path).resolve()
    merged = {}
    if merge_source:
        src = Path(merge_source).expanduser()
        if src.exists():
            merged = json.loads(src.read_text(encoding="utf-8"))
        else:
            print(f"⚠️  merge source missing, skipping: {src}")

    skills = {}
    counts = {}
    duplicates = []
    seen = {}
    for group in ["system-skills", "user-skills"]:
        grp_dir = base / group
        if not grp_dir.exists():
            continue
        group_count = 0
        for d in sorted(p for p in grp_dir.iterdir() if p.is_dir()):
            skill_file = d / "SKILL.md"
            nested = [] if skill_file.exists() else sorted(
                p.relative_to(base).as_posix() for p in d.rglob("SKILL.md") if ".git" not in p.parts
            )
            if not skill_file.exists() and not nested:
                continue
            group_count += 1
            meta = parse_frontmatter(skill_file) if skill_file.exists() else {}
            entry = {
                "group": group,
                "path": (d / "SKILL.md").relative_to(base).as_posix() if skill_file.exists()
                        else d.relative_to(base).as_posix(),
                "version": meta.get("version") or "1.0",
                "description": re.sub(r"\s+", " ", meta.get("description", "")).strip(),
            }
            if nested:
                entry["nested_skills"] = nested
                if not entry["description"]:
                    sample = ", ".join(p.split("/")[-2] for p in nested[:4])
                    entry["description"] = (
                        f"Multi-skill package bundling {len(nested)} skill specifications ({sample}"
                        f"{', ...' if len(nested) > 4 else ''})."
                    )
            prev = merged.get("skills", {}).get(d.name, {})
            for inherited in ("triggers", "depends_on"):
                values = prev.get(inherited) or []
                if values:
                    entry[inherited] = values
            if prev.get("version"):
                entry["version"] = prev["version"]
            key = d.name
            if key in seen:
                duplicates.append({"name": d.name, "groups": [seen[key], group]})
                skills[f"{seen[key]}/{d.name}"] = skills.pop(d.name)
                key = f"{group}/{d.name}"
            seen[d.name] = group
            skills[key] = entry
        counts[group] = group_count

    registry = {
        "schema_version": "2.0",
        "repository": "polymath-void/ai-agents-skills-workspace",
        "generated_by": "organize_skills.py --registry",
        "path_standard": "repo-relative; never absolute, never symlinked",
        "counts": {**counts, "total": sum(counts.values())},
        "skills": skills,
        "duplicates": duplicates,
        "dependencies": merged.get("dependencies", {}),
        "workers": merged.get("workers", {}),
    }
    out = base / "registry.json"
    out.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"✅ registry.json written: {registry['counts']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Organize and sync AI Agent skills")
    parser.add_argument("--sync", action="store_true", help="Sync skills from active runtime directories")
    parser.add_argument("--audit", action="store_true", help="Audit skill completeness")
    parser.add_argument("--registry", action="store_true", help="Rebuild repo-relative registry.json")
    parser.add_argument("--merge", metavar="REGISTRY_JSON",
                        help="Local runtime registry to inherit triggers/depends_on/workers from")
    args = parser.parse_args()

    current_dir = os.path.dirname(os.path.abspath(__file__))
    if args.sync:
        sync_from_runtime(current_dir)
    if not args.registry and not args.sync:
        organize_loose_skills(current_dir)
    if args.registry:
        build_registry(current_dir, args.merge or os.environ.get("SKILLS_REGISTRY_MERGE"))
    if args.audit or (not args.sync and not args.registry):
        audit_skills(current_dir)
