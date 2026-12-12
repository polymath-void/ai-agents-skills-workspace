"""
EnvSentinel — Git Guard
Pre-commit validation with semantic diff analysis, branch protection, secret scanning
"""
import subprocess
import re
import os
from pathlib import Path
from typing import List, Optional, Dict, Any, Set
from dataclasses import dataclass, asdict
from enum import Enum

from scanner import Issue, Severity
from policy_engine import PolicyEngine


class GitGuard:
    """Git pre-commit/push validation with semantic awareness"""
    
    def __init__(self, workspace: Path, policy: PolicyEngine):
        self.workspace = workspace
        self.policy = policy
        self.git_config = policy.config.get("git", {})
    
    def check_staged(self, staged_only: bool = True, all_branches: bool = False) -> List[Issue]:
        """Check staged changes for issues"""
        issues = []
        
        # Get staged files
        staged_files = self._get_staged_files() if staged_only else self._get_all_changed_files()
        
        if not staged_files:
            return issues
        
        # 1. Secret scan on staged content
        issues.extend(self._scan_staged_secrets(staged_files))
        
        # 2. Branch protection
        issues.extend(self._check_branch_protection())
        
        # 3. Commit message validation (if commit-msg hook)
        # This would be called separately in commit-msg hook
        
        # 4. Semantic diff analysis
        issues.extend(self._semantic_diff_analysis(staged_files))
        
        # 5. Jage semantic versioning check
        issues.extend(self._check_jage_versioning(staged_files))
        
        return issues
    
    def _get_staged_files(self) -> List[Path]:
        """Get list of staged files"""
        try:
            result = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                cwd=self.workspace, capture_output=True, text=True, timeout=10
            )
            if result.returncode != 0:
                return []
            
            files = []
            for line in result.stdout.strip().split("\n"):
                if line:
                    f = self.workspace / line
                    if f.exists():
                        files.append(f)
            return files
        except Exception:
            return []
    
    def _get_all_changed_files(self) -> List[Path]:
        """Get all changed files (staged + unstaged)"""
        try:
            result = subprocess.run(
                ["git", "diff", "--name-only"],
                cwd=self.workspace, capture_output=True, text=True, timeout=10
            )
            if result.returncode != 0:
                return []
            
            files = []
            for line in result.stdout.strip().split("\n"):
                if line:
                    f = self.workspace / line
                    if f.exists():
                        files.append(f)
            return files
        except Exception:
            return []
    
    def _get_current_branch(self) -> str:
        """Get current git branch"""
        try:
            result = subprocess.run(
                ["git", "branch", "--show-current"],
                cwd=self.workspace, capture_output=True, text=True, timeout=5
            )
            return result.stdout.strip()
        except Exception:
            return "unknown"
    
    def _scan_staged_secrets(self, files: List[Path]) -> List[Issue]:
        """Scan staged content for secrets"""
        issues = []
        
        for file_path in files:
            try:
                # Get staged content
                result = subprocess.run(
                    ["git", "show", f":{file_path.relative_to(self.workspace)}"],
                    cwd=self.workspace, capture_output=True, text=True, timeout=10
                )
                if result.returncode != 0:
                    continue
                
                content = result.stdout
                issues.extend(self._scan_content_for_secrets(file_path, content))
            except Exception:
                pass
        
        return issues
    
    def _scan_content_for_secrets(self, file_path: Path, content: str) -> List[Issue]:
        """Scan content for secret patterns"""
        issues = []
        
        secret_patterns = [
            (r"AKIA[0-9A-Z]{16}", "AWS Access Key ID"),
            (r"ghp_[a-zA-Z0-9]{36}", "GitHub Personal Access Token"),
            (r"ghs_[a-zA-Z0-9]{36}", "GitHub Secret"),
            (r"sk-[a-zA-Z0-9]{48}", "OpenAI API Key"),
            (r"sk-proj-[a-zA-Z0-9]{48}", "OpenAI Project API Key"),
            (r"xoxb-[0-9]{12}-[0-9]{12}-[a-zA-Z0-9]{24}", "Slack Bot Token"),
            (r"xoxp-[0-9]{12}-[0-9]{12}-[0-9]{12}-[a-zA-Z0-9]{32}", "Slack User Token"),
            (r"ya29\.[0-9A-Za-z\-_]+", "Google OAuth Token"),
            (r"eyJ[A-Za-z0-9\-_]+\.eyJ[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+", "JWT Token"),
            (r"-----BEGIN (RSA |EC )?PRIVATE KEY-----", "Private Key"),
            (r"password\s*[:=]\s*[^\s]{8,}", "Password in plaintext"),
            (r"api[_-]?key\s*[:=]\s*[^\s]{16,}", "API Key"),
            (r"secret\s*[:=]\s*[^\s]{16,}", "Secret"),
        ]
        
        lines = content.splitlines()
        for i, line in enumerate(lines, 1):
            for pattern, desc in secret_patterns:
                if re.search(pattern, line, re.IGNORECASE):
                    # Skip if it's a test/mock/placeholder
                    if any(skip in line.lower() for skip in ["test", "mock", "example", "placeholder", "dummy", "xxx", "***"]):
                        continue
                    
                    issues.append(Issue(
                        rule_id="ENV005",
                        severity="critical",
                        message=f"Secret detected in staged content: {desc}",
                        file=str(file_path.relative_to(self.workspace)),
                        line=i,
                        auto_fixable=False,
                        fix_hint="Remove secret from code, use secret manager",
                    ))
        
        # Entropy check for suspicious strings
        for i, line in enumerate(lines, 1):
            # Look for high-entropy strings > 20 chars
            candidates = re.findall(r'[A-Za-z0-9+/=]{20,}', line)
            for candidate in candidates:
                entropy = self._calculate_entropy(candidate)
                if entropy > 4.5:
                    # Skip known low-entropy
                    if not any(skip in candidate.lower() for skip in ["localhost", "test", "example", "placeholder"]):
                        issues.append(Issue(
                            rule_id="ENV005",
                            severity="warning",
                            message=f"High-entropy string detected (possible secret): {candidate[:20]}...",
                            file=str(file_path.relative_to(self.workspace)),
                            line=i,
                            auto_fixable=False,
                        ))
        
        return issues
    
    def _calculate_entropy(self, s: str) -> float:
        """Calculate Shannon entropy"""
        import math
        if not s:
            return 0
        freq = {}
        for c in s:
            freq[c] = freq.get(c, 0) + 1
        return -sum((count/len(s)) * math.log2(count/len(s)) for count in freq.values())
    
    def _check_branch_protection(self) -> List[Issue]:
        """Check if committing to protected branch"""
        issues = []
        
        protected_branches = self.git_config.get("protected_branches", ["main", "master", "release/*"])
        current_branch = self._get_current_branch()
        
        for protected in protected_branches:
            if protected.endswith("*"):
                prefix = protected[:-1]
                if current_branch.startswith(prefix):
                    issues.append(Issue(
                        rule_id="ENV006",
                        severity="error",
                        message=f"Direct commit to protected branch '{current_branch}' (matches '{protected}')",
                        auto_fixable=False,
                        fix_hint="Create feature branch and open PR",
                    ))
                    break
            elif current_branch == protected:
                issues.append(Issue(
                    rule_id="ENV006",
                    severity="error",
                    message=f"Direct commit to protected branch '{current_branch}'",
                    auto_fixable=False,
                    fix_hint="Create feature branch and open PR",
                ))
                break
        
        return issues
    
    def _semantic_diff_analysis(self, files: List[Path]) -> List[Issue]:
        """Analyze semantic impact of changes"""
        issues = []
        
        # Check for config file changes that might affect other files
        config_files = [f for f in files if self._is_config_file(f)]
        
        for config_file in config_files:
            # Get diff
            try:
                result = subprocess.run(
                    ["git", "diff", "--cached", str(config_file.relative_to(self.workspace))],
                    cwd=self.workspace, capture_output=True, text=True, timeout=10
                )
                if result.returncode != 0:
                    continue
                
                diff = result.stdout
                
                # Check for endpoint changes
                if self._looks_like_endpoint_change(diff):
                    issues.append(Issue(
                        rule_id="ENV007",
                        severity="warning",
                        message=f"Endpoint configuration changed in {config_file.name}",
                        file=str(config_file.relative_to(self.workspace)),
                        auto_fixable=False,
                        fix_hint="Verify all consumers updated; run 'env-sentinel endpoint-check'",
                    ))
                
                # Check for removed required keys
                removed_keys = self._get_removed_keys(diff)
                for key in removed_keys:
                    issues.append(Issue(
                        rule_id="ENV001",
                        severity="error",
                        message=f"Required key removed: {key}",
                        file=str(config_file.relative_to(self.workspace)),
                        auto_fixable=False,
                    ))
                
            except Exception:
                pass
        
        return issues
    
    def _is_config_file(self, file_path: Path) -> bool:
        """Check if file is a config file"""
        name = file_path.name.lower()
        suffix = file_path.suffix.lower()
        
        config_names = [".env", "config", "settings", "docker-compose", ".yaml", ".yml", ".json", ".toml"]
        return any(name.startswith(cn) or name.endswith(cn) or suffix == cn for cn in config_names)
    
    def _looks_like_endpoint_change(self, diff: str) -> bool:
        """Check if diff contains endpoint changes"""
        endpoint_indicators = [
            "api", "endpoint", "url", "host", "base_url", "baseurl",
            "http://", "https://", "localhost", "127.0.0.1"
        ]
        
        # Look for added/removed lines with endpoint patterns
        for line in diff.splitlines():
            if line.startswith("+") or line.startswith("-"):
                line_lower = line.lower()
                if any(ind in line_lower for ind in endpoint_indicators):
                    return True
        return False
    
    def _get_removed_keys(self, diff: str) -> List[str]:
        """Extract keys removed in diff"""
        removed = []
        for line in diff.splitlines():
            if line.startswith("-") and not line.startswith("---"):
                # Look for KEY=VALUE pattern
                match = re.match(r"^-([A-Za-z_][A-Za-z0-9_]*)\s*=", line)
                if match:
                    removed.append(match.group(1))
        return removed
    
    def _check_jage_versioning(self, files: List[Path]) -> List[Issue]:
        """Check if config changes require Jage version bump"""
        issues = []
        
        if not self.git_config.get("jage_semantic_versioning", True):
            return issues
        
        # Check if any config file has breaking changes
        config_files = [f for f in files if self._is_config_file(f)]
        if not config_files:
            return issues
        
        # Check if jage is available and status
        try:
            result = subprocess.run(
                ["jage", "status"],
                cwd=self.workspace, capture_output=True, text=True, timeout=10
            )
            if result.returncode == 0:
                # Parse jage status for pending breaking changes
                if "breaking" in result.stdout.lower() or "major" in result.stdout.lower():
                    issues.append(Issue(
                        rule_id="ENV010",
                        severity="warning",
                        message="Config changes may require semantic version bump (major)",
                        auto_fixable=True,
                        fix_hint="Run 'jage push' to record semantic version",
                    ))
        except FileNotFoundError:
            pass  # jage not installed
        except Exception:
            pass
        
        return issues
    
    def validate_commit_message(self, message: str) -> List[Issue]:
        """Validate commit message follows conventional commits"""
        issues = []
        
        if not self.git_config.get("conventional_commits", True):
            return issues
        
        # Conventional commit pattern
        pattern = r"^(feat|fix|docs|style|refactor|perf|test|chore|build|ci|revert)(\(.+\))?: .+"
        
        if not re.match(pattern, message.strip()):
            issues.append(Issue(
                rule_id="GIT001",
                severity="error",
                message="Commit message does not follow Conventional Commits format",
                auto_fixable=False,
                fix_hint="Use format: type(scope): description (e.g., feat(auth): add OAuth2)",
            ))
        
        # Check for breaking change indicator
        if "BREAKING CHANGE" in message or message.strip().endswith("!"):
            # This is good for major version bumps
            pass
        
        return issues