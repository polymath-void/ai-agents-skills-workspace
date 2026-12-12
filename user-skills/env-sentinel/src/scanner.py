"""
EnvSentinel — Environment Variable Scanner
AST-aware scanning of config files for semantic validation
"""
import os
import re
import json
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any, Set
from dataclasses import dataclass, asdict
from enum import Enum

from policy_engine import PolicyEngine, EnvironmentPolicy


class Severity(Enum):
    CRITICAL = "critical"
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class Issue:
    rule_id: str
    severity: str
    message: str
    file: Optional[str] = None
    line: Optional[int] = None
    column: Optional[int] = None
    auto_fixable: bool = False
    fix_hint: Optional[str] = None
    context: Optional[Dict[str, Any]] = None

    def to_dict(self) -> Dict:
        return asdict(self)


class EnvScanner:
    """Scans environment configuration files for semantic issues"""
    
    # File patterns to scan
    CONFIG_PATTERNS = [
        "**/.env*",
        "**/config.*",
        "**/settings.*",
        "**/docker-compose*.y*ml",
        "**/*.env",
        "**/kubernetes/*.y*ml",
        "**/k8s/*.y*ml",
        "**/helm/**/values.y*ml",
    ]
    
    # Known secret patterns (high entropy + known prefixes)
    SECRET_PATTERNS = [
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
    ]
    
    def __init__(self, workspace: Path, policy: PolicyEngine):
        self.workspace = workspace
        self.policy = policy
        self._code_symbols_cache: Dict[str, Set[str]] = {}
    
    def scan(self) -> List[Issue]:
        """Scan entire workspace for env issues"""
        issues = []
        
        # Find all config files
        config_files = self._find_config_files()
        
        for config_file in config_files:
            issues.extend(self.validate_file(config_file))
        
        # Cross-file analysis
        issues.extend(self._check_cross_file_consistency(config_files))
        
        return issues
    
    def validate_file(self, file_path: Path) -> List[Issue]:
        """Validate a single config file"""
        issues = []
        
        try:
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            issues.append(Issue(
                rule_id="ENV999",
                severity="warning",
                message=f"Could not read file: {e}",
                file=str(file_path),
            ))
            return issues
        
        # Determine file type and parse
        if file_path.name.startswith(".env"):
            issues.extend(self._validate_dotenv(file_path, content))
        elif file_path.suffix in (".yaml", ".yml"):
            issues.extend(self._validate_yaml(file_path, content))
        elif file_path.suffix in (".json",):
            issues.extend(self._validate_json(file_path, content))
        elif file_path.suffix in (".py",):
            issues.extend(self._validate_python_config(file_path, content))
        elif file_path.suffix in (".js", ".ts", ".jsx", ".tsx"):
            issues.extend(self._validate_js_config(file_path, content))
        elif file_path.suffix in (".toml",):
            issues.extend(self._validate_toml(file_path, content))
        
        return issues
    
    def _find_config_files(self) -> List[Path]:
        """Find all configuration files in workspace"""
        files = []
        for pattern in self.CONFIG_PATTERNS:
            files.extend(self.workspace.glob(pattern))
        
        # Filter out node_modules, .git, venv, __pycache__
        filtered = []
        for f in files:
            parts = set(f.parts)
            if not any(skip in parts for skip in ["node_modules", ".git", "__pycache__", "venv", ".venv", "dist", "build"]):
                filtered.append(f)
        
        return list(set(filtered))
    
    def _validate_dotenv(self, file_path: Path, content: str) -> List[Issue]:
        """Validate .env file"""
        issues = []
        lines = content.splitlines()
        
        env_vars = {}
        for i, line in enumerate(lines, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            
            # Parse KEY=VALUE
            match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$", line)
            if not match:
                issues.append(Issue(
                    rule_id="ENV000",
                    severity="warning",
                    message=f"Invalid line format: {line[:50]}",
                    file=str(file_path),
                    line=i,
                ))
                continue
            
            key, value = match.groups()
            env_vars[key] = value.strip('"\'')
            
            # Check for secrets inline
            issues.extend(self._check_inline_secrets(file_path, i, key, value))
        
        # Check required keys for this environment
        env_name = self._infer_environment(file_path)
        env_policy = self.policy.get_environment(env_name)
        
        if env_policy:
            # Required keys
            for required in env_policy.required_keys:
                if required not in env_vars:
                    issues.append(Issue(
                        rule_id="ENV001",
                        severity="error",
                        message=f"Required environment variable missing: {required}",
                        file=str(file_path),
                        auto_fixable=False,
                        fix_hint=f"Add {required}=<value> to {file_path.name}",
                    ))
            
            # Type/format validation
            for key, expected_pattern in env_policy.types.items():
                if key in env_vars:
                    value = env_vars[key]
                    if not self._matches_type(value, expected_pattern):
                        issues.append(Issue(
                            rule_id="ENV003",
                            severity="error",
                            message=f"Type mismatch for {key}: expected {expected_pattern}, got {value[:30]}",
                            file=str(file_path),
                            auto_fixable=False,
                        ))
            
            # Forbidden patterns (e.g., localhost in prod)
            for forbidden in env_policy.forbidden_patterns:
                for key, value in env_vars.items():
                    if forbidden in value:
                        issues.append(Issue(
                            rule_id="ENV004",
                            severity="error" if env_name == "production" else "warning",
                            message=f"Forbidden pattern '{forbidden}' in {key}: {value[:50]}",
                            file=str(file_path),
                            auto_fixable=env_name != "production",
                            fix_hint=f"Replace {forbidden} with production value",
                        ))
        
        # Check for unused vars (cross-referenced with code)
        used_vars = self._get_used_env_vars()
        for key in env_vars:
            if key not in used_vars:
                issues.append(Issue(
                    rule_id="ENV002",
                    severity="warning",
                    message=f"Environment variable defined but not used in code: {key}",
                    file=str(file_path),
                    auto_fixable=True,
                    fix_hint=f"Remove {key} or add usage in code",
                ))
        
        return issues
    
    def _validate_yaml(self, file_path: Path, content: str) -> List[Issue]:
        """Validate YAML config (docker-compose, k8s, etc.)"""
        issues = []
        
        try:
            data = yaml.safe_load(content)
        except yaml.YAMLError as e:
            issues.append(Issue(
                rule_id="ENV000",
                severity="error",
                message=f"Invalid YAML: {e}",
                file=str(file_path),
            ))
            return issues
        
        if not data:
            return issues
        
        # Docker Compose validation
        if "services" in data:
            issues.extend(self._validate_docker_compose(file_path, data))
        
        # Kubernetes validation
        if "kind" in data and "apiVersion" in data:
            issues.extend(self._validate_kubernetes(file_path, data))
        
        # Generic env key extraction
        issues.extend(self._extract_and_validate_env_keys(file_path, data, ""))
        
        return issues
    
    def _validate_docker_compose(self, file_path: Path, data: Dict) -> List[Issue]:
        """Validate docker-compose services"""
        issues = []
        
        services = data.get("services", {})
        for svc_name, svc_config in services.items():
            env = svc_config.get("environment", {})
            if isinstance(env, list):
                # Array format: ["KEY=value", "KEY2=value2"]
                env_dict = {}
                for item in env:
                    if "=" in item:
                        k, v = item.split("=", 1)
                        env_dict[k] = v
                env = env_dict
            
            if isinstance(env, dict):
                for key, value in env.items():
                    # Check for secrets
                    issues.extend(self._check_inline_secrets(file_path, 0, key, str(value)))
                    
                    # Validate against policy
                    env_name = self._infer_environment(file_path)
                    env_policy = self.policy.get_environment(env_name)
                    if env_policy:
                        for forbidden in env_policy.forbidden_patterns:
                            if forbidden in str(value):
                                issues.append(Issue(
                                    rule_id="ENV004",
                                    severity="error" if env_name == "production" else "warning",
                                    message=f"Service '{svc_name}': forbidden pattern '{forbidden}' in {key}",
                                    file=str(file_path),
                                    auto_fixable=env_name != "production",
                                ))
        
        return issues
    
    def _validate_kubernetes(self, file_path: Path, data: Dict) -> List[Issue]:
        """Validate Kubernetes manifests"""
        issues = []
        # Simplified - would need full K8s schema validation
        return issues
    
    def _validate_json(self, file_path: Path, content: str) -> List[Issue]:
        """Validate JSON config"""
        issues = []
        try:
            data = json.loads(content)
            issues.extend(self._extract_and_validate_env_keys(file_path, data, ""))
        except json.JSONDecodeError as e:
            issues.append(Issue(
                rule_id="ENV000",
                severity="error",
                message=f"Invalid JSON: {e}",
                file=str(file_path),
            ))
        return issues
    
    def _validate_python_config(self, file_path: Path, content: str) -> List[Issue]:
        """Validate Python config (pydantic BaseSettings, etc.)"""
        issues = []
        
        # Extract os.getenv() calls
        getenv_pattern = r'os\.getenv\(["\']([A-Za-z_][A-Za-z0-9_]*)["\']'
        for match in re.finditer(getenv_pattern, content):
            var_name = match.group(1)
            line = content[:match.start()].count("\n") + 1
            
            # Check if var is defined in any .env file
            if not self._is_var_defined_anywhere(var_name):
                issues.append(Issue(
                    rule_id="ENV008",
                    severity="error",
                    message=f"Code references undefined env var: {var_name}",
                    file=str(file_path),
                    line=line,
                    auto_fixable=False,
                    fix_hint=f"Define {var_name} in appropriate .env file",
                ))
        
        # Extract pydantic Field definitions
        # This would need AST parsing for full accuracy
        return issues
    
    def _validate_js_config(self, file_path: Path, content: str) -> List[Issue]:
        """Validate JS/TS config (process.env, import.meta.env)"""
        issues = []
        
        # process.env.VAR_NAME
        pattern = r'process\.env\.([A-Za-z_][A-Za-z0-9_]*)'
        for match in re.finditer(pattern, content):
            var_name = match.group(1)
            line = content[:match.start()].count("\n") + 1
            
            if not self._is_var_defined_anywhere(var_name):
                issues.append(Issue(
                    rule_id="ENV008",
                    severity="error",
                    message=f"Code references undefined env var: {var_name}",
                    file=str(file_path),
                    line=line,
                ))
        
        # import.meta.env.VAR_NAME (Vite)
        pattern = r'import\.meta\.env\.([A-Za-z_][A-Za-z0-9_]*)'
        for match in re.finditer(pattern, content):
            var_name = match.group(1)
            line = content[:match.start()].count("\n") + 1
            
            if not self._is_var_defined_anywhere(var_name):
                issues.append(Issue(
                    rule_id="ENV008",
                    severity="error",
                    message=f"Vite config references undefined env var: {var_name}",
                    file=str(file_path),
                    line=line,
                ))
        
        return issues
    
    def _validate_toml(self, file_path: Path, content: str) -> List[Issue]:
        """Validate TOML config"""
        issues = []
        try:
            import tomli
            data = tomli.loads(content)
            issues.extend(self._extract_and_validate_env_keys(file_path, data, ""))
        except Exception:
            pass
        return issues
    
    def _extract_and_validate_env_keys(self, file_path: Path, data: Any, prefix: str) -> List[Issue]:
        """Recursively extract env-like keys from nested config"""
        issues = []
        
        if isinstance(data, dict):
            for key, value in data.items():
                full_key = f"{prefix}.{key}" if prefix else key
                
                # Check if this looks like an env var reference
                if isinstance(value, str) and value.startswith("${") and value.endswith("}"):
                    env_var = value[2:-1]
                    if not self._is_var_defined_anywhere(env_var):
                        issues.append(Issue(
                            rule_id="ENV008",
                            severity="error",
                            message=f"Config references undefined env var: {env_var}",
                            file=str(file_path),
                        ))
                
                issues.extend(self._extract_and_validate_env_keys(file_path, value, full_key))
        
        elif isinstance(data, list):
            for i, item in enumerate(data):
                issues.extend(self._extract_and_validate_env_keys(file_path, item, f"{prefix}[{i}]"))
        
        return issues
    
    def _check_inline_secrets(self, file_path: Path, line: int, key: str, value: str) -> List[Issue]:
        """Check for secrets in env values"""
        issues = []
        
        for pattern, desc in self.SECRET_PATTERNS:
            if re.search(pattern, value):
                issues.append(Issue(
                    rule_id="ENV005",
                    severity="critical",
                    message=f"Secret detected in {key}: {desc}",
                    file=str(file_path),
                    line=line if line > 0 else None,
                    auto_fixable=False,
                    fix_hint=f"Move {key} to secret manager, use env var reference",
                ))
        
        # Entropy check for high-entropy strings
        if len(value) > 20 and self._calculate_entropy(value) > 4.5:
            # Skip known low-entropy patterns
            if not any(skip in value.lower() for skip in ["localhost", "test", "example", "dummy", "placeholder"]):
                issues.append(Issue(
                    rule_id="ENV005",
                    severity="warning",
                    message=f"High-entropy value in {key} (possible secret)",
                    file=str(file_path),
                    line=line if line > 0 else None,
                    auto_fixable=False,
                ))
        
        return issues
    
    def _calculate_entropy(self, s: str) -> float:
        """Calculate Shannon entropy of string"""
        import math
        if not s:
            return 0
        freq = {}
        for c in s:
            freq[c] = freq.get(c, 0) + 1
        entropy = -sum((count/len(s)) * math.log2(count/len(s)) for count in freq.values())
        return entropy
    
    def _matches_type(self, value: str, expected: str) -> bool:
        """Check if value matches expected type/pattern"""
        if expected.startswith("http"):
            return value.startswith(expected)
        elif expected.startswith("postgresql://"):
            return value.startswith("postgresql://") or value.startswith("postgres://")
        elif expected.startswith("redis://"):
            return value.startswith("redis://")
        elif expected.startswith("mongodb://"):
            return value.startswith("mongodb://")
        return True  # Default allow
    
    def _infer_environment(self, file_path: Path) -> str:
        """Infer environment from file path/name"""
        name = file_path.name.lower()
        path_str = str(file_path).lower()
        
        if "prod" in name or "prod" in path_str:
            return "production"
        elif "stag" in name or "stag" in path_str:
            return "staging"
        elif "dev" in name or "local" in name:
            return "development"
        elif "test" in name or "ci" in name:
            return "test"
        
        # Check parent directories
        for part in file_path.parts:
            if part in ("production", "prod", "staging", "stage", "development", "dev", "test"):
                return part.replace("prod", "production").replace("stag", "staging").replace("dev", "development")
        
        return "development"  # Default
    
    def _is_var_defined_anywhere(self, var_name: str) -> bool:
        """Check if env var is defined in any config file"""
        # Check actual environment
        if var_name in os.environ:
            return True
        
        # Check .env files
        for env_file in self.workspace.glob("**/.env*"):
            if env_file.is_file():
                try:
                    content = env_file.read_text()
                    if re.search(rf"^{re.escape(var_name)}\s*=", content, re.MULTILINE):
                        return True
                except Exception:
                    pass
        
        return False
    
    def _get_used_env_vars(self) -> Set[str]:
        """Get all env vars used in codebase (cached)"""
        cache_key = "used_env_vars"
        if cache_key in self._code_symbols_cache:
            return self._code_symbols_cache[cache_key]
        
        used = set()
        
        # Scan Python files
        for py_file in self.workspace.rglob("*.py"):
            if any(skip in py_file.parts for skip in ["node_modules", ".git", "__pycache__", "venv", ".venv"]):
                continue
            try:
                content = py_file.read_text(encoding="utf-8", errors="ignore")
                for match in re.finditer(r'os\.getenv\(["\']([A-Za-z_][A-Za-z0-9_]*)["\']', content):
                    used.add(match.group(1))
                for match in re.finditer(r'os\.environ\[["\']([A-Za-z_][A-Za-z0-9_]*)["\']\]', content):
                    used.add(match.group(1))
            except Exception:
                pass
        
        # Scan JS/TS files
        for js_file in self.workspace.rglob("*.[jt]s*"):
            if any(skip in js_file.parts for skip in ["node_modules", ".git", "dist", "build"]):
                continue
            try:
                content = js_file.read_text(encoding="utf-8", errors="ignore")
                for match in re.finditer(r'process\.env\.([A-Za-z_][A-Za-z0-9_]*)', content):
                    used.add(match.group(1))
                for match in re.finditer(r'import\.meta\.env\.([A-Za-z_][A-Za-z0-9_]*)', content):
                    used.add(match.group(1))
            except Exception:
                pass
        
        self._code_symbols_cache[cache_key] = used
        return used
    
    def _check_cross_file_consistency(self, config_files: List[Path]) -> List[Issue]:
        """Check for duplicate keys, conflicts across files"""
        issues = []
        
        # Collect all keys per file
        file_keys: Dict[Path, Dict[str, str]] = {}
        for f in config_files:
            if f.name.startswith(".env"):
                try:
                    content = f.read_text()
                    keys = {}
                    for line in content.splitlines():
                        line = line.strip()
                        if line and not line.startswith("#"):
                            match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=", line)
                            if match:
                                keys[match.group(1)] = line
                    file_keys[f] = keys
                except Exception:
                    pass
        
        # Check duplicates
        key_to_files: Dict[str, List[Path]] = {}
        for f, keys in file_keys.items():
            for key in keys:
                if key not in key_to_files:
                    key_to_files[key] = []
                key_to_files[key].append(f)
        
        for key, files in key_to_files.items():
            if len(files) > 1:
                issues.append(Issue(
                    rule_id="ENV009",
                    severity="warning",
                    message=f"Duplicate env key '{key}' defined in {len(files)} files",
                    file=str(files[0]),
                    auto_fixable=True,
                    fix_hint=f"Consolidate {key} into single source of truth",
                    context={"files": [str(f) for f in files]},
                ))
        
        return issues
    
    def generate_policy(self, from_file: Optional[str] = None) -> Dict:
        """Generate policy.yaml from existing configuration"""
        policy = {
            "version": 1,
            "environments": [
                {"name": "development", "prefix": "DEV_", "allow_insecure": True},
                {"name": "staging", "prefix": "STAGING_", "require_approval": True},
                {"name": "production", "prefix": "PROD_", "require_approval": True, "block_on_warn": True},
            ],
            "schemas": [],
            "git": {
                "protected_branches": ["main", "master", "release/*"],
                "require_signed_commits": True,
                "conventional_commits": True,
                "jage_semantic_versioning": True,
                "secret_scan": {
                    "enabled": True,
                    "entropy_threshold": 4.5,
                }
            },
            "endpoints": {
                "validate_against_openapi": True,
                "openapi_spec": "docs/openapi.yaml",
                "health_check_timeout": 5,
                "allow_http_in_dev": True,
                "block_http_in_prod": True,
            },
            "secrets": {
                "managers": [
                    {"name": "1password", "vaults": ["Development", "Production"]},
                    {"name": "bitwarden", "collections": ["Projects"]},
                ],
                "auto_sync": False,
                "rotate_on_leak": True,
            }
        }
        
        # Analyze existing .env files to infer schemas
        schemas = []
        for env_file in self.workspace.glob("**/.env*"):
            if env_file.is_file():
                try:
                    content = env_file.read_text()
                    keys = []
                    for line in content.splitlines():
                        line = line.strip()
                        if line and not line.startswith("#"):
                            match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=", line)
                            if match:
                                keys.append(match.group(1))
                    
                    if keys:
                        env_name = self._infer_environment(env_file)
                        schemas.append({
                            "pattern": str(env_file.relative_to(self.workspace)),
                            "required_keys": keys,
                            "types": {},
                            "forbidden_patterns": ["localhost", "127.0.0.1"] if env_name == "production" else [],
                        })
                except Exception:
                    pass
        
        policy["schemas"] = schemas
        return policy