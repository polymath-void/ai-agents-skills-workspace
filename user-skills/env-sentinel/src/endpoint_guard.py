"""
EnvSentinel — Endpoint Guard
Validates API endpoints against OpenAPI spec, detects mismatches, drift
"""
import json
import re
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass, asdict
from urllib.parse import urlparse

from scanner import Issue
from policy_engine import PolicyEngine


class EndpointGuard:
    """Validates endpoint configurations across codebase"""
    
    def __init__(self, workspace: Path, policy: PolicyEngine):
        self.workspace = workspace
        self.policy = policy
        self.endpoint_config = policy.config.get("endpoints", {})
        self.openapi_spec_path = self.workspace / self.endpoint_config.get("openapi_spec", "docs/openapi.yaml")
        self.openapi_spec = self._load_openapi_spec()
    
    def scan(self) -> List[Issue]:
        """Scan codebase for endpoint issues"""
        issues = []
        
        # 1. Extract all endpoint definitions from config
        config_endpoints = self._extract_config_endpoints()
        
        # 2. Extract all endpoint usages from code
        code_endpoints = self._extract_code_endpoints()
        
        # 3. Validate against OpenAPI spec
        if self.openapi_spec:
            issues.extend(self._validate_against_openapi(config_endpoints))
            issues.extend(self._validate_against_openapi(code_endpoints))
        
        # 4. Check for mismatches between config and code
        issues.extend(self._check_config_code_consistency(config_endpoints, code_endpoints))
        
        # 5. Check for insecure endpoints in production
        issues.extend(self._check_insecure_endpoints(config_endpoints))
        issues.extend(self._check_insecure_endpoints(code_endpoints))
        
        # 6. Check for stale/dead endpoints (using NodeOS blast radius)
        issues.extend(self._check_stale_endpoints(config_endpoints, code_endpoints))
        
        return issues
    
    def _load_openapi_spec(self) -> Optional[Dict]:
        """Load OpenAPI specification"""
        if not self.openapi_spec_path.exists():
            return None
        
        try:
            import yaml
            content = self.openapi_spec_path.read_text()
            if self.openapi_spec_path.suffix in (".yaml", ".yml"):
                return yaml.safe_load(content)
            else:
                return json.loads(content)
        except Exception:
            return None
    
    def _extract_config_endpoints(self) -> List[Dict[str, Any]]:
        """Extract endpoint URLs from config files"""
        endpoints = []
        
        # Scan .env files
        for env_file in self.workspace.glob("**/.env*"):
            if env_file.is_file():
                try:
                    content = env_file.read_text()
                    for line in content.splitlines():
                        line = line.strip()
                        if line and not line.startswith("#"):
                            match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.+)$", line)
                            if match:
                                key, value = match.groups()
                                value = value.strip('"\'')
                                if self._looks_like_url(value):
                                    endpoints.append({
                                        "key": key,
                                        "url": value,
                                        "source": "config",
                                        "file": str(env_file.relative_to(self.workspace)),
                                    })
                except Exception:
                    pass
        
        # Scan docker-compose
        for compose_file in self.workspace.glob("**/docker-compose*.y*ml"):
            try:
                import yaml
                content = compose_file.read_text()
                data = yaml.safe_load(content)
                if data and "services" in data:
                    for svc_name, svc_config in data["services"].items():
                        env = svc_config.get("environment", {})
                        if isinstance(env, list):
                            env_dict = {}
                            for item in env:
                                if "=" in item:
                                    k, v = item.split("=", 1)
                                    env_dict[k] = v
                            env = env_dict
                        
                        if isinstance(env, dict):
                            for key, value in env.items():
                                if self._looks_like_url(str(value)):
                                    endpoints.append({
                                        "key": key,
                                        "url": str(value),
                                        "source": "docker-compose",
                                        "file": str(compose_file.relative_to(self.workspace)),
                                        "service": svc_name,
                                    })
            except Exception:
                pass
        
        return endpoints
    
    def _extract_code_endpoints(self) -> List[Dict[str, Any]]:
        """Extract endpoint URLs from source code"""
        endpoints = []
        
        # Patterns for endpoint usage
        patterns = [
            # Python
            (r'["\'](https?://[^"\']+)["\']', "python_string"),
            (r'os\.getenv\(["\']([A-Za-z_][A-Za-z0-9_]*)["\']\)', "python_getenv"),
            # JavaScript/TypeScript
            (r'["\'](https?://[^"\']+)["\']', "js_string"),
            (r'process\.env\.([A-Za-z_][A-Za-z0-9_]*)', "js_process_env"),
            (r'import\.meta\.env\.([A-Za-z_][A-Za-z0-9_]*)', "js_import_meta"),
        ]
        
        # Scan Python files
        for py_file in self.workspace.rglob("*.py"):
            if any(skip in py_file.parts for skip in ["node_modules", ".git", "__pycache__", "venv", ".venv", "dist", "build"]):
                continue
            try:
                content = py_file.read_text(encoding="utf-8", errors="ignore")
                for pattern, source in patterns:
                    for match in re.finditer(pattern, content):
                        if source == "python_getenv":
                            var_name = match.group(1)
                            # Try to resolve from config
                            resolved = self._resolve_env_var(var_name)
                            if resolved and self._looks_like_url(resolved):
                                endpoints.append({
                                    "key": var_name,
                                    "url": resolved,
                                    "source": "code",
                                    "file": str(py_file.relative_to(self.workspace)),
                                    "line": content[:match.start()].count("\n") + 1,
                                })
                        else:
                            url = match.group(1)
                            if self._looks_like_url(url):
                                endpoints.append({
                                    "key": "inline",
                                    "url": url,
                                    "source": "code",
                                    "file": str(py_file.relative_to(self.workspace)),
                                    "line": content[:match.start()].count("\n") + 1,
                                })
            except Exception:
                pass
        
        # Scan JS/TS files
        for js_file in self.workspace.rglob("*.[jt]s*"):
            if any(skip in js_file.parts for skip in ["node_modules", ".git", "dist", "build", ".next", ".nuxt"]):
                continue
            try:
                content = js_file.read_text(encoding="utf-8", errors="ignore")
                for pattern, source in patterns:
                    if source in ("python_getenv", "python_string"):
                        continue
                    for match in re.finditer(pattern, content):
                        if source in ("js_process_env", "js_import_meta"):
                            var_name = match.group(1)
                            resolved = self._resolve_env_var(var_name)
                            if resolved and self._looks_like_url(resolved):
                                endpoints.append({
                                    "key": var_name,
                                    "url": resolved,
                                    "source": "code",
                                    "file": str(js_file.relative_to(self.workspace)),
                                    "line": content[:match.start()].count("\n") + 1,
                                })
                        else:
                            url = match.group(1)
                            if self._looks_like_url(url):
                                endpoints.append({
                                    "key": "inline",
                                    "url": url,
                                    "source": "code",
                                    "file": str(js_file.relative_to(self.workspace)),
                                    "line": content[:match.start()].count("\n") + 1,
                                })
            except Exception:
                pass
        
        return endpoints
    
    def _resolve_env_var(self, var_name: str) -> Optional[str]:
        """Resolve env var from config files or environment"""
        import os
        # Check actual environment
        if var_name in os.environ:
            return os.environ[var_name]
        
        # Check .env files
        for env_file in self.workspace.glob("**/.env*"):
            try:
                content = env_file.read_text()
                match = re.search(rf"^{re.escape(var_name)}\s*=\s*(.+)$", content, re.MULTILINE)
                if match:
                    return match.group(1).strip('"\'')
            except Exception:
                pass
        
        return None
    
    def _looks_like_url(self, value: str) -> bool:
        """Check if string looks like a URL"""
        if not value or len(value) < 10:
            return False
        try:
            parsed = urlparse(value)
            return bool(parsed.scheme and parsed.netloc)
        except Exception:
            return False
    
    def _validate_against_openapi(self, endpoints: List[Dict]) -> List[Issue]:
        """Validate endpoints against OpenAPI spec"""
        issues = []
        
        if not self.openapi_spec:
            return issues
        
        # Extract servers from OpenAPI
        openapi_servers = set()
        if "servers" in self.openapi_spec:
            for server in self.openapi_spec["servers"]:
                if "url" in server:
                    openapi_servers.add(server["url"].rstrip("/"))
        
        # Extract paths as base paths
        openapi_paths = set()
        if "paths" in self.openapi_spec:
            for path in self.openapi_spec["paths"]:
                # Convert OpenAPI path to base URL pattern
                pass  # Complex - would need full path matching
        
        for ep in endpoints:
            url = ep["url"]
            parsed = urlparse(url)
            base_url = f"{parsed.scheme}://{parsed.netloc}".rstrip("/")
            
            # Check if base URL matches any OpenAPI server
            matched = False
            for server in openapi_servers:
                if base_url.startswith(server.rstrip("/")) or server.rstrip("/").startswith(base_url):
                    matched = True
                    break
            
            if not matched and openapi_servers:
                issues.append(Issue(
                    rule_id="ENV007",
                    severity="warning",
                    message=f"Endpoint '{url}' not found in OpenAPI spec servers: {', '.join(openapi_servers)}",
                    file=ep.get("file"),
                    line=ep.get("line"),
                    auto_fixable=False,
                ))
        
        return issues
    
    def _check_config_code_consistency(self, config_eps: List[Dict], code_eps: List[Dict]) -> List[Issue]:
        """Check for mismatches between config and code"""
        issues = []
        
        # Build map of config endpoints by key
        config_by_key = {}
        for ep in config_eps:
            key = ep["key"]
            if key not in config_by_key:
                config_by_key[key] = []
            config_by_key[key].append(ep)
        
        # Check code references
        for ep in code_eps:
            key = ep["key"]
            if key != "inline" and key in config_by_key:
                # Compare URLs
                code_url = ep["url"]
                for config_ep in config_by_key[key]:
                    config_url = config_ep["url"]
                    if self._normalize_url(code_url) != self._normalize_url(config_url):
                        issues.append(Issue(
                            rule_id="ENV007",
                            severity="error",
                            message=f"Endpoint mismatch for '{key}': config={config_url}, code={code_url}",
                            file=ep.get("file"),
                            line=ep.get("line"),
                            auto_fixable=False,
                            fix_hint=f"Align {key} in config and code",
                        ))
        
        return issues
    
    def _normalize_url(self, url: str) -> str:
        """Normalize URL for comparison"""
        try:
            parsed = urlparse(url)
            # Remove trailing slash, default ports
            netloc = parsed.netloc
            if parsed.scheme == "https" and netloc.endswith(":443"):
                netloc = netloc[:-4]
            elif parsed.scheme == "http" and netloc.endswith(":80"):
                netloc = netloc[:-3]
            return f"{parsed.scheme}://{netloc}{parsed.path.rstrip('/')}"
        except Exception:
            return url
    
    def _check_insecure_endpoints(self, endpoints: List[Dict]) -> List[Issue]:
        """Check for HTTP in production, localhost in prod configs"""
        issues = []
        
        allow_http_dev = self.endpoint_config.get("allow_http_in_dev", True)
        block_http_prod = self.endpoint_config.get("block_http_in_prod", True)
        
        for ep in endpoints:
            url = ep["url"]
            parsed = urlparse(url)
            file_path = ep.get("file", "")
            
            # Determine environment from file path
            env = self._infer_env_from_file(file_path)
            
            # Check HTTP in production
            if parsed.scheme == "http" and block_http_prod and env == "production":
                issues.append(Issue(
                    rule_id="ENV004",
                    severity="error",
                    message=f"Insecure HTTP endpoint in production config: {url}",
                    file=file_path,
                    line=ep.get("line"),
                    auto_fixable=False,
                    fix_hint="Use HTTPS for production endpoints",
                ))
            elif parsed.scheme == "http" and not allow_http_dev and env != "development":
                issues.append(Issue(
                    rule_id="ENV004",
                    severity="warning",
                    message=f"Insecure HTTP endpoint in {env} config: {url}",
                    file=file_path,
                    line=ep.get("line"),
                    auto_fixable=False,
                ))
            
            # Check localhost/127.0.0.1 in non-dev
            if parsed.hostname in ("localhost", "127.0.0.1", "0.0.0.0") and env != "development":
                issues.append(Issue(
                    rule_id="ENV004",
                    severity="error" if env == "production" else "warning",
                    message=f"Localhost endpoint in {env} config: {url}",
                    file=file_path,
                    line=ep.get("line"),
                    auto_fixable=env != "production",
                    fix_hint=f"Replace with {env} environment URL",
                ))
        
        return issues
    
    def _infer_env_from_file(self, file_path: str) -> str:
        """Infer environment from file path"""
        path_lower = file_path.lower()
        
        if "prod" in path_lower:
            return "production"
        elif "stag" in path_lower:
            return "staging"
        elif "dev" in path_lower or "local" in path_lower:
            return "development"
        elif "test" in path_lower or "ci" in path_lower:
            return "test"
        
        return "development"
    
    def _check_stale_endpoints(self, config_eps: List[Dict], code_eps: List[Dict]) -> List[Issue]:
        """Check for endpoints defined in config but not used in code (ghost neighbors)"""
        issues = []
        
        # Get used keys from code
        used_keys = set()
        for ep in code_eps:
            if ep["key"] != "inline":
                used_keys.add(ep["key"])
        
        # Check config keys not used
        for ep in config_eps:
            if ep["key"] not in used_keys and ep["key"] != "inline":
                # Check if it's a known optional key
                optional_keys = {"NODE_ENV", "LOG_LEVEL", "DEBUG", "PORT", "HOST"}
                if ep["key"] not in optional_keys:
                    issues.append(Issue(
                        rule_id="ENV002",
                        severity="warning",
                        message=f"Endpoint defined in config but not used in code: {ep['key']}={ep['url']}",
                        file=ep.get("file"),
                        auto_fixable=True,
                        fix_hint=f"Remove unused endpoint {ep['key']} or add usage",
                    ))
        
        # Check for inline URLs in code not in config (should be centralized)
        for ep in code_eps:
            if ep["key"] == "inline":
                issues.append(Issue(
                    rule_id="ENV011",
                    severity="warning",
                    message=f"Inline URL in code should be centralized in config: {ep['url']}",
                    file=ep.get("file"),
                    line=ep.get("line"),
                    auto_fixable=False,
                    fix_hint="Move to .env file and reference via env var",
                ))
        
        return issues