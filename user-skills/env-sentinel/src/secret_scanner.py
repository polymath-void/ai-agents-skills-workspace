"""
EnvSentinel — Secret Scanner
High-entropy and pattern-based secret detection
"""
import os
import re
import math
from pathlib import Path
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from scanner import Issue
from policy_engine import PolicyEngine


@dataclass
class SecretMatch:
    pattern: str
    description: str
    matched_text: str
    file: str
    line: int
    entropy: float


class SecretScanner:
    """Scans for secrets in codebase"""
    
    # High-confidence secret patterns
    SECRET_PATTERNS = [
        # Cloud provider keys
        (r"AKIA[0-9A-Z]{16}", "AWS Access Key ID"),
        (r"[A-Za-z0-9/+=]{40}", "AWS Secret Access Key"),
        (r"ghp_[a-zA-Z0-9]{36}", "GitHub Personal Access Token (classic)"),
        (r"ghs_[a-zA-Z0-9]{36}", "GitHub Secret"),
        (r"gho_[a-zA-Z0-9]{36}", "GitHub OAuth Token"),
        (r"github_pat_[a-zA-Z0-9_]{82}", "GitHub Fine-grained PAT"),
        
        # AI/ML APIs
        (r"sk-[a-zA-Z0-9]{48}", "OpenAI API Key"),
        (r"sk-proj-[a-zA-Z0-9]{48}", "OpenAI Project API Key"),
        (r"sk-ant-[a-zA-Z0-9\-_]{95}", "Anthropic API Key"),
        (r"AIza[0-9A-Za-z\-_]{35}", "Google API Key"),
        
        # Communication
        (r"xoxb-[0-9]{12}-[0-9]{12}-[a-zA-Z0-9]{24}", "Slack Bot Token"),
        (r"xoxp-[0-9]{12}-[0-9]{12}-[0-9]{12}-[a-zA-Z0-9]{32}", "Slack User Token"),
        (r"xapp-[0-9]{12}-[0-9]{12}-[a-zA-Z0-9]{24}", "Slack App Token"),
        
        # Database/Infrastructure
        (r"postgresql://[^:\s]+:[^@\s]+@[^/\s]+", "PostgreSQL Connection String"),
        (r"mysql://[^:\s]+:[^@\s]+@[^/\s]+", "MySQL Connection String"),
        (r"mongodb://[^:\s]+:[^@\s]+@[^/\s]+", "MongoDB Connection String"),
        (r"redis://[^:\s]+:[^@\s]+@[^/\s]+", "Redis Connection String"),
        
        # Generic secrets
        (r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----", "Private Key"),
        (r"-----BEGIN CERTIFICATE-----", "Certificate"),
        (r"eyJ[A-Za-z0-9\-_]+\.eyJ[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+", "JWT Token"),
        
        # Generic patterns (lower confidence)
        (r"(?i)(api[_-]?key|secret|password|token)\s*[:=]\s*[^\s]{16,}", "Generic Secret"),
    ]
    
    # File extensions to scan
    SCAN_EXTENSIONS = {
        ".py", ".js", ".ts", ".jsx", ".tsx", ".json", ".yaml", ".yml",
        ".toml", ".ini", ".cfg", ".conf", ".env", ".properties",
        ".java", ".kt", ".go", ".rs", ".cpp", ".c", ".h", ".cs",
        ".php", ".rb", ".sh", ".bash", ".zsh", ".fish",
        ".dockerfile", ".dockerignore", ".gitignore",
    }
    
    # Files/dirs to skip
    SKIP_PATTERNS = [
        "node_modules", ".git", "__pycache__", "venv", ".venv",
        "dist", "build", ".next", ".nuxt", "target", "out",
        ".pytest_cache", ".mypy_cache", ".ruff_cache",
        "coverage", ".coverage", "htmlcov",
        "*.min.js", "*.bundle.js", "*.map",
    ]
    
    def __init__(self, policy: PolicyEngine):
        self.policy = policy
        secret_config = policy.config.get("git", {}).get("secret_scan", {})
        self.entropy_threshold = secret_config.get("entropy_threshold", 4.5)
        self.enabled = secret_config.get("enabled", True)
    
    def scan(self, workspace: Path) -> List[Issue]:
        """Scan workspace for secrets"""
        if not self.enabled:
            return []
        
        issues = []
        matches = self._find_secrets(workspace)
        
        for match in matches:
            severity = "critical" if match.entropy > self.entropy_threshold else "warning"
            
            # Skip if in test file
            if self._is_test_file(match.file):
                severity = "info"
            
            issues.append(Issue(
                rule_id="ENV005",
                severity=severity,
                message=f"Secret detected: {match.description} (entropy: {match.entropy:.2f})",
                file=match.file,
                line=match.line,
                auto_fixable=False,
                fix_hint=f"Remove {match.description} from code, use secret manager",
                context={
                    "pattern": match.pattern,
                    "matched_text": match.matched_text[:50] + "..." if len(match.matched_text) > 50 else match.matched_text,
                    "entropy": match.entropy,
                }
            ))
        
        return issues
    
    def _find_secrets(self, workspace: Path) -> List[SecretMatch]:
        """Find all secrets in workspace"""
        matches = []
        
        for file_path in self._get_scannable_files(workspace):
            try:
                content = file_path.read_text(encoding="utf-8", errors="ignore")
                file_matches = self._scan_file(file_path, content)
                matches.extend(file_matches)
            except Exception:
                pass
        
        return matches
    
    def _get_scannable_files(self, workspace: Path) -> List[Path]:
        """Get list of files to scan using pruned directory traversal"""
        files = []
        skip_dirs = {
            "node_modules", ".git", "__pycache__", "venv", ".venv",
            "dist", "build", ".next", ".nuxt", "target", "out",
            ".pytest_cache", ".mypy_cache", ".ruff_cache",
            "coverage", ".coverage", "htmlcov",
        }
        for root, dirs, filenames in os.walk(workspace):
            dirs[:] = [d for d in dirs if d not in skip_dirs and not d.startswith(".")]
            for filename in filenames:
                fp = Path(root) / filename
                ext = fp.suffix.lower()
                if ext in self.SCAN_EXTENSIONS:
                    if not self._should_skip(fp):
                        files.append(fp)
                elif not ext and filename.lower() in ("dockerfile", "makefile", "jenkinsfile", "vagrantfile", "procfile"):
                    if not self._should_skip(fp):
                        files.append(fp)
        return files
    
    def _should_skip(self, file_path: Path) -> bool:
        """Check if file should be skipped"""
        path_str = str(file_path)
        
        for skip in self.SKIP_PATTERNS:
            if skip in path_str:
                return True
            
            # Check for glob patterns
            if "*" in skip:
                pattern = skip.replace("*", ".*")
                if re.search(pattern, file_path.name):
                    return True
        
        # Skip very large files (>1MB)
        try:
            if file_path.stat().st_size > 1_000_000:
                return True
        except Exception:
            pass
        
        return False
    
    def _is_test_file(self, file_path: str) -> bool:
        """Check if file is a test file"""
        test_indicators = [
            "test_", "_test.", ".test.", ".spec.", "__tests__", "__mocks__",
            "tests/", "test/", "spec/", "__snapshots__",
        ]
        path_lower = file_path.lower()
        return any(ind in path_lower for ind in test_indicators)
    
    def _scan_file(self, file_path: Path, content: str) -> List[SecretMatch]:
        """Scan a single file for secrets"""
        matches = []
        lines = content.splitlines()
        
        for line_num, line in enumerate(lines, 1):
            # Skip comments
            stripped = line.strip()
            if stripped.startswith("#") or stripped.startswith("//") or stripped.startswith("/*"):
                continue
            
            # Pattern-based detection
            for pattern, description in self.SECRET_PATTERNS:
                for match in re.finditer(pattern, line):
                    matched = match.group(0)
                    
                    # Skip obvious false positives
                    if self._is_false_positive(matched, description, line):
                        continue
                    
                    entropy = self._calculate_entropy(matched)
                    
                    matches.append(SecretMatch(
                        pattern=pattern,
                        description=description,
                        matched_text=matched,
                        file=str(file_path),
                        line=line_num,
                        entropy=entropy,
                    ))
            
            # Entropy-based detection for unpatterned strings
            # Look for strings that might be secrets
            entropy_matches = self._find_high_entropy_strings(line, line_num, file_path)
            matches.extend(entropy_matches)
        
        return matches
    
    def _is_false_positive(self, matched: str, description: str, line: str) -> bool:
        """Check if match is likely a false positive"""
        line_lower = line.lower()
        matched_lower = matched.lower()
        
        # Common false positive indicators
        false_positive_indicators = [
            "test", "mock", "example", "placeholder", "dummy", "fake",
            "xxx", "yyy", "zzz", "***", "///", "---", "===",
            "your_key", "your_secret", "your_token", "your_password",
            "insert_key", "insert_secret", "insert_token",
            "change_me", "replace_me", "todo", "fixme",
        ]
        
        for indicator in false_positive_indicators:
            if indicator in line_lower or indicator in matched_lower:
                return True
        
        # Skip if it's in a comment-like context
        if any(prefix in line for prefix in ["# ", "// ", "/* ", "* "]):
            return True
        
        # Skip known public/test values
        known_public = [
            "sk-test-", "pk_test_", "sk_live_test", "whsec_test_",
            "AKIAIOSFODNN7EXAMPLE",  # AWS example key
        ]
        for known in known_public:
            if known in matched:
                return True
        
        return False
    
    def _find_high_entropy_strings(self, line: str, line_num: int, file_path: Path) -> List[SecretMatch]:
        """Find high-entropy strings that might be secrets"""
        matches = []
        
        # Find candidate strings (alphanumeric + common secret chars, 20+ chars)
        candidates = re.findall(r'[A-Za-z0-9+/=_\-]{20,}', line)
        
        for candidate in candidates:
            entropy = self._calculate_entropy(candidate)
            
            if entropy > self.entropy_threshold:
                # Additional filters
                if self._looks_like_secret(candidate, line):
                    matches.append(SecretMatch(
                        pattern="high_entropy",
                        description=f"High-entropy string (possible secret, entropy={entropy:.2f})",
                        matched_text=candidate,
                        file=str(file_path),
                        line=line_num,
                        entropy=entropy,
                    ))
        
        return matches
    
    def _looks_like_secret(self, candidate: str, line: str) -> bool:
        """Heuristic: does this look like a secret assignment?"""
        line_lower = line.lower()
        
        # Check if near secret-like keywords
        secret_keywords = [
            "key", "secret", "token", "password", "passwd", "pwd",
            "api", "auth", "credential", "private", "cert", "pem",
        ]
        
        for keyword in secret_keywords:
            if keyword in line_lower:
                return True
        
        # Check assignment patterns
        if any(op in line for op in ["=", ":", "=>", "->"]):
            return True
        
        # Check for base64-like (common for encoded secrets)
        if re.match(r'^[A-Za-z0-9+/]+={0,2}$', candidate):
            return True
        
        return False
    
    def _calculate_entropy(self, s: str) -> float:
        """Calculate Shannon entropy of string"""
        if not s:
            return 0.0
        
        freq = {}
        for c in s:
            freq[c] = freq.get(c, 0) + 1
        
        entropy = 0.0
        length = len(s)
        for count in freq.values():
            p = count / length
            entropy -= p * math.log2(p)
        
        return entropy
    
    def scan_staged(self, workspace: Path) -> List[Issue]:
        """Scan only staged git changes"""
        issues = []
        
        try:
            # Get staged files
            result = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                cwd=workspace, capture_output=True, text=True, timeout=10
            )
            
            if result.returncode != 0:
                return issues
            
            for file_str in result.stdout.strip().split("\n"):
                if not file_str:
                    continue
                
                file_path = workspace / file_str
                if not file_path.exists():
                    continue
                
                # Get staged content
                content_result = subprocess.run(
                    ["git", "show", f":{file_str}"],
                    cwd=workspace, capture_output=True, text=True, timeout=10
                )
                
                if content_result.returncode == 0:
                    file_issues = self._scan_file_content(file_path, content_result.stdout)
                    issues.extend(file_issues)
        
        except Exception:
            pass
        
        return issues
    
    def _scan_file_content(self, file_path: Path, content: str) -> List[Issue]:
        """Scan file content for secrets"""
        issues = []
        matches = self._scan_file(file_path, content)
        
        for match in matches:
            severity = "critical" if match.entropy > self.entropy_threshold else "warning"
            
            if self._is_test_file(str(file_path)):
                severity = "info"
            
            issues.append(Issue(
                rule_id="ENV005",
                severity=severity,
                message=f"Secret detected in staged content: {match.description} (entropy: {match.entropy:.2f})",
                file=str(file_path),
                line=match.line,
                auto_fixable=False,
                fix_hint=f"Remove {match.description} from code, use secret manager",
            ))
        
        return issues


import subprocess