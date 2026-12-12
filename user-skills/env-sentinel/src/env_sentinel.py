#!/usr/bin/env python3
"""
EnvSentinel — Semantic Environment Guardian
Main CLI entry point
"""
import argparse
import json
import os
import sys
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Any

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from scanner import EnvScanner
from git_guard import GitGuard
from endpoint_guard import EndpointGuard
from policy_engine import PolicyEngine
from fixer import AutoFixer
from secret_scanner import SecretScanner


class EnvSentinel:
    def __init__(self, workspace: Path = None):
        self.workspace = workspace or Path.cwd()
        self.policy_path = self.workspace / ".envsentinel" / "policy.yaml"
        self.policy = PolicyEngine.load(self.policy_path)
        self.scanner = EnvScanner(self.workspace, self.policy)
        self.git_guard = GitGuard(self.workspace, self.policy)
        self.endpoint_guard = EndpointGuard(self.workspace, self.policy)
        self.fixer = AutoFixer(self.workspace, self.policy)
        self.secret_scanner = SecretScanner(self.policy)

    def scan(self, args) -> int:
        """Full workspace scan"""
        # Safety Guard: Refuse unbounded scans across the umbrella workspace root or $HOME
        resolved_ws = self.workspace.resolve()
        umbrella_roots = {
            Path(os.path.expanduser("~")).resolve(),
            Path(os.path.expanduser("~/Projects")).resolve(),
        }
        if resolved_ws in umbrella_roots:
            print(f"❌ [Safety Guard] Cannot run full unpruned scan on umbrella root: {resolved_ws}")
            print("Scope scan strictly to a specific sub-project with '-w <subproject>' or run 'env-sentinel git-check --staged'.")
            return 1

        print(f"🔍 Scanning workspace: {self.workspace}")
        
        results = {
            "env_issues": self.scanner.scan(),
            "secret_issues": self.secret_scanner.scan(self.workspace),
            "endpoint_issues": self.endpoint_guard.scan(),
        }
        
        total_errors = sum(len([i for i in v if i.severity == "error"]) for v in results.values())
        total_warnings = sum(len([i for i in v if i.severity == "warning"]) for v in results.values())
        total_critical = sum(len([i for i in v if i.severity == "critical"]) for v in results.values())
        
        self._print_results(results)
        
        if args.json:
            print(json.dumps({
                "errors": total_errors,
                "warnings": total_warnings,
                "critical": total_critical,
                "issues": {k: [i.to_dict() for i in v] for k, v in results.items()}
            }, indent=2))
        
        if total_critical > 0:
            return 2
        elif total_errors > 0:
            return 1
        return 0

    def validate(self, args) -> int:
        """Validate specific file"""
        target = Path(args.file)
        if not target.exists():
            print(f"❌ File not found: {target}")
            return 1
        
        issues = self.scanner.validate_file(target)
        for issue in issues:
            print(f"  {issue.severity.upper()}: {issue.message} ({target}:{issue.line})")
        
        return 1 if any(i.severity in ("error", "critical") for i in issues) else 0

    def git_check(self, args) -> int:
        """Pre-commit git validation"""
        print("🔒 Git guard: checking staged changes...")
        
        issues = self.git_guard.check_staged(args.staged)
        
        for issue in issues:
            icon = "🔴" if issue.severity == "critical" else "❌" if issue.severity == "error" else "⚠️"
            print(f"  {icon} [{issue.rule_id}] {issue.message}")
            if issue.file:
                print(f"      {issue.file}:{issue.line}")
            if issue.fix_hint:
                print(f"      💡 Fix: {issue.fix_hint}")
        
        if args.json:
            print(json.dumps([i.to_dict() for i in issues], indent=2))
        
        critical = [i for i in issues if i.severity == "critical"]
        errors = [i for i in issues if i.severity == "error"]
        
        if critical:
            print(f"\n🛑 {len(critical)} critical issue(s) - commit blocked")
            return 2
        elif errors:
            print(f"\n❌ {len(errors)} error(s) - commit blocked")
            return 1
        
        print("✅ Git check passed")
        return 0

    def endpoint_check(self, args) -> int:
        """Validate endpoints against OpenAPI spec"""
        print("🌐 Endpoint validation...")
        
        issues = self.endpoint_guard.scan()
        
        for issue in issues:
            icon = "❌" if issue.severity == "error" else "⚠️"
            print(f"  {icon} [{issue.rule_id}] {issue.message}")
            if issue.file:
                print(f"      {issue.file}:{issue.line}")
        
        if args.json:
            print(json.dumps([i.to_dict() for i in issues], indent=2))
        
        return 1 if any(i.severity == "error" for i in issues) else 0

    def fix(self, args) -> int:
        """Auto-fix safe issues"""
        print("🔧 Auto-fixing safe issues...")
        
        # Scan first
        all_issues = (
            self.scanner.scan() +
            self.secret_scanner.scan(self.workspace) +
            self.endpoint_guard.scan()
        )
        
        fixable = [i for i in all_issues if i.auto_fixable and i.severity != "critical"]
        
        if not fixable:
            print("  No auto-fixable issues found")
            return 0
        
        print(f"  Found {len(fixable)} fixable issue(s)")
        
        if args.dry_run:
            for issue in fixable:
                print(f"  [DRY-RUN] Would fix [{issue.rule_id}]: {issue.message}")
            return 0
        
        fixed = 0
        for issue in fixable:
            if self.fixer.apply(issue):
                print(f"  ✅ Fixed [{issue.rule_id}]: {issue.message}")
                fixed += 1
            else:
                print(f"  ❌ Failed to fix [{issue.rule_id}]: {issue.message}")
        
        print(f"\n  Fixed {fixed}/{len(fixable)} issues")
        return 0

    def policy_gen(self, args) -> int:
        """Generate policy from existing config"""
        print("📝 Generating policy from existing configuration...")
        
        policy = self.scanner.generate_policy(args.from_file)
        
        output = Path(args.output) if args.output else self.policy_path
        output.parent.mkdir(parents=True, exist_ok=True)
        
        import yaml
        with open(output, "w") as f:
            yaml.dump(policy, f, default_flow_style=False, sort_keys=False)
        
        print(f"  ✅ Policy written to: {output}")
        return 0

    def install_hooks(self, args) -> int:
        """Install git hooks"""
        hooks_dir = self.workspace / ".git" / "hooks"
        if not hooks_dir.exists():
            print("❌ Not a git repository")
            return 1
        
        # Pre-commit hook
        pre_commit = hooks_dir / "pre-commit"
        hook_content = '''#!/usr/bin/env bash
# EnvSentinel pre-commit hook
set -e
env-sentinel git-check --staged || exit $?
'''
        pre_commit.write_text(hook_content)
        pre_commit.chmod(0o755)
        
        # Pre-push hook
        pre_push = hooks_dir / "pre-push"
        push_content = '''#!/usr/bin/env bash
# EnvSentinel pre-push hook
set -e
env-sentinel git-check --staged --all-branches || exit $?
'''
        pre_push.write_text(push_content)
        pre_push.chmod(0o755)
        
        print("✅ Git hooks installed:")
        print(f"  - {pre_commit}")
        print(f"  - {pre_push}")
        return 0

    def install_precommit(self, args) -> int:
        """Generate .pre-commit-config.yaml"""
        config = self.workspace / ".pre-commit-config.yaml"
        
        content = '''repos:
  - repo: local
    hooks:
      - id: env-sentinel
        name: EnvSentinel Semantic Check
        entry: env-sentinel git-check --staged
        language: system
        types: [text, python, javascript, typescript, yaml, toml, json, dockerfile]
        stages: [commit, push]
        always_run: false
        verbose: true
'''
        config.write_text(content)
        print(f"✅ Generated {config}")
        print("  Run: pre-commit install")
        return 0

    def sync(self, args) -> int:
        """Sync secrets to manager"""
        print(f"🔐 Syncing secrets to {args.to}...")
        
        # This would integrate with 1Password CLI, Bitwarden CLI, etc.
        print("  ⚠️  Secret sync not yet implemented")
        print("  Supported managers: 1password (op), bitwarden (bw), vault")
        return 0

    def _print_results(self, results: Dict[str, List]):
        for category, issues in results.items():
            if not issues:
                continue
            print(f"\n📋 {category.replace('_', ' ').title()}:")
            for issue in issues:
                icon = {"critical": "🔴", "error": "❌", "warning": "⚠️", "info": "ℹ️"}.get(issue.severity, "•")
                print(f"  {icon} [{issue.rule_id}] {issue.message}")
                if issue.file:
                    print(f"      📄 {issue.file}:{issue.line}")


def main():
    parser = argparse.ArgumentParser(
        prog="env-sentinel",
        description="Semantic Environment Guardian — Prevent env drift, secret leaks, endpoint mismatches",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  env-sentinel scan                          # Full workspace scan
  env-sentinel validate .env.production      # Validate specific file
  env-sentinel git-check --staged            # Pre-commit validation
  env-sentinel endpoint-check                # Validate API endpoints
  env-sentinel fix --dry-run                 # Preview auto-fixes
  env-sentinel fix                           # Apply safe auto-fixes
  env-sentinel policy-gen --from .env.example # Generate policy
  env-sentinel install-hooks                 # Install git hooks
  env-sentinel install-precommit             # Generate pre-commit config
  env-sentinel sync --to 1password           # Sync to secret manager
        """
    )
    parser.add_argument("--json", action="store_true", help="Output JSON")
    parser.add_argument("--workspace", "-w", type=Path, help="Workspace root")
    
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    # scan
    p_scan = subparsers.add_parser("scan", help="Full workspace scan")
    
    # validate
    p_val = subparsers.add_parser("validate", help="Validate specific file")
    p_val.add_argument("file", help="File to validate")
    
    # git-check
    p_git = subparsers.add_parser("git-check", help="Pre-commit git validation")
    p_git.add_argument("--staged", action="store_true", help="Check only staged files")
    p_git.add_argument("--all-branches", action="store_true", help="Check all branches")
    
    # endpoint-check
    p_ep = subparsers.add_parser("endpoint-check", help="Validate endpoints")
    
    # fix
    p_fix = subparsers.add_parser("fix", help="Auto-fix safe issues")
    p_fix.add_argument("--dry-run", action="store_true", help="Preview fixes only")
    
    # policy-gen
    p_pol = subparsers.add_parser("policy-gen", help="Generate policy from config")
    p_pol.add_argument("--from", dest="from_file", help="Source config file")
    p_pol.add_argument("--output", "-o", help="Output policy file")
    
    # install-hooks
    subparsers.add_parser("install-hooks", help="Install git hooks")
    
    # install-precommit
    subparsers.add_parser("install-precommit", help="Generate .pre-commit-config.yaml")
    
    # sync
    p_sync = subparsers.add_parser("sync", help="Sync secrets to manager")
    p_sync.add_argument("--to", required=True, choices=["1password", "bitwarden", "vault"], help="Secret manager")
    p_sync.add_argument("--vault", help="Vault/collection name")
    
    args = parser.parse_args()
    
    workspace = args.workspace or Path.cwd()
    sentinel = EnvSentinel(workspace)
    
    commands = {
        "scan": sentinel.scan,
        "validate": sentinel.validate,
        "git-check": sentinel.git_check,
        "endpoint-check": sentinel.endpoint_check,
        "fix": sentinel.fix,
        "policy-gen": sentinel.policy_gen,
        "install-hooks": sentinel.install_hooks,
        "install-precommit": sentinel.install_precommit,
        "sync": sentinel.sync,
    }
    
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())