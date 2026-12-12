"""
EnvSentinel — Policy Engine
Declarative policy configuration with schema validation
"""
import os
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class EnvironmentPolicy:
    name: str
    prefix: str = ""
    allow_insecure: bool = False
    require_approval: bool = False
    block_on_warn: bool = False
    required_keys: List[str] = field(default_factory=list)
    types: Dict[str, str] = field(default_factory=dict)
    forbidden_patterns: List[str] = field(default_factory=list)


class PolicyEngine:
    """Loads and manages validation policies"""
    
    DEFAULT_POLICY = {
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
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self._environments: Dict[str, EnvironmentPolicy] = {}
        self._load_environments()
    
    @classmethod
    def load(cls, policy_path: Path) -> "PolicyEngine":
        """Load policy from file, falling back to defaults"""
        config = cls.DEFAULT_POLICY.copy()
        
        if policy_path.exists():
            try:
                content = policy_path.read_text()
                if policy_path.suffix in (".yaml", ".yml"):
                    user_config = yaml.safe_load(content)
                else:
                    import json
                    user_config = json.loads(content)
                
                if user_config:
                    # Deep merge
                    config = cls._deep_merge(config, user_config)
            except Exception as e:
                print(f"Warning: Could not load policy from {policy_path}: {e}")
        
        return cls(config)
    
    @staticmethod
    def _deep_merge(base: Dict, override: Dict) -> Dict:
        """Deep merge two dictionaries"""
        result = base.copy()
        for key, value in override.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = PolicyEngine._deep_merge(result[key], value)
            elif key in result and isinstance(result[key], list) and isinstance(value, list):
                # For lists, replace (or could merge unique)
                result[key] = value
            else:
                result[key] = value
        return result
    
    def _load_environments(self):
        """Load environment policies"""
        for env_config in self.config.get("environments", []):
            env = EnvironmentPolicy(
                name=env_config["name"],
                prefix=env_config.get("prefix", ""),
                allow_insecure=env_config.get("allow_insecure", False),
                require_approval=env_config.get("require_approval", False),
                block_on_warn=env_config.get("block_on_warn", False),
                required_keys=env_config.get("required_keys", []),
                types=env_config.get("types", {}),
                forbidden_patterns=env_config.get("forbidden_patterns", []),
            )
            self._environments[env.name] = env
    
    def get_environment(self, name: str) -> Optional[EnvironmentPolicy]:
        """Get environment policy by name"""
        return self._environments.get(name)
    
    def get_all_environments(self) -> List[EnvironmentPolicy]:
        """Get all environment policies"""
        return list(self._environments.values())
    
    def validate_schema(self, data: Dict[str, Any], schema_name: str) -> List[str]:
        """Validate data against a named schema"""
        errors = []
        
        for schema in self.config.get("schemas", []):
            if schema.get("name") == schema_name or schema.get("pattern") == schema_name:
                # Check required keys
                for required in schema.get("required_keys", []):
                    if required not in data:
                        errors.append(f"Missing required key: {required}")
                
                # Check types
                for key, expected_type in schema.get("types", {}).items():
                    if key in data:
                        if not self._check_type(data[key], expected_type):
                            errors.append(f"Type mismatch for {key}: expected {expected_type}")
                
                # Check forbidden patterns
                for forbidden in schema.get("forbidden_patterns", []):
                    for key, value in data.items():
                        if isinstance(value, str) and forbidden in value:
                            errors.append(f"Forbidden pattern '{forbidden}' in {key}")
        
        return errors
    
    def _check_type(self, value: Any, expected_type: str) -> bool:
        """Check if value matches expected type"""
        if expected_type == "url" or expected_type.startswith("http"):
            if not isinstance(value, str):
                return False
            try:
                from urllib.parse import urlparse
                parsed = urlparse(value)
                return bool(parsed.scheme and parsed.netloc)
            except Exception:
                return False
        elif expected_type == "int":
            return isinstance(value, int) or (isinstance(value, str) and value.isdigit())
        elif expected_type == "bool":
            return isinstance(value, bool) or (isinstance(value, str) and value.lower() in ("true", "false", "1", "0"))
        elif expected_type == "json":
            if isinstance(value, str):
                try:
                    import json
                    json.loads(value)
                    return True
                except Exception:
                    return False
            return isinstance(value, (dict, list))
        return True  # Unknown type, allow
    
    def get_git_config(self) -> Dict[str, Any]:
        """Get git configuration"""
        return self.config.get("git", {})
    
    def get_endpoint_config(self) -> Dict[str, Any]:
        """Get endpoint configuration"""
        return self.config.get("endpoints", {})
    
    def get_secrets_config(self) -> Dict[str, Any]:
        """Get secrets configuration"""
        return self.config.get("secrets", {})
    
    def to_dict(self) -> Dict[str, Any]:
        """Export policy as dictionary"""
        return self.config.copy()
    
    def save(self, policy_path: Path):
        """Save policy to file"""
        policy_path.parent.mkdir(parents=True, exist_ok=True)
        with open(policy_path, "w") as f:
            yaml.dump(self.config, f, default_flow_style=False, sort_keys=False)