"""
EnvSentinel — Auto Fixer
Applies safe automatic fixes for detected issues
"""
import re
from pathlib import Path
from typing import List, Optional
from scanner import Issue


class AutoFixer:
    """Applies automatic fixes for safe issues"""
    
    def __init__(self, workspace: Path, policy):
        self.workspace = workspace
        self.policy = policy
    
    def apply(self, issue: Issue) -> bool:
        """Apply fix for a specific issue"""
        try:
            if issue.rule_id == "ENV002":  # Unused env var
                return self._fix_unused_var(issue)
            elif issue.rule_id == "ENV004":  # Forbidden pattern (dev endpoint in prod)
                return self._fix_forbidden_pattern(issue)
            elif issue.rule_id == "ENV009":  # Duplicate keys
                return self._fix_duplicate_keys(issue)
            elif issue.rule_id == "ENV010":  # Jage version bump
                return self._fix_jage_version(issue)
            return False
        except Exception as e:
            print(f"    Fix failed: {e}")
            return False
    
    def _fix_unused_var(self, issue: Issue) -> bool:
        """Remove unused environment variable from .env file"""
        if not issue.file or not issue.context:
            return False
        
        # Extract var name from message
        match = re.search(r"variable defined but not used in code: (\w+)", issue.message)
        if not match:
            return False
        
        var_name = match.group(1)
        file_path = self.workspace / issue.file
        
        if not file_path.exists():
            return False
        
        try:
            content = file_path.read_text()
            lines = content.splitlines()
            
            # Remove line with this variable
            new_lines = []
            for line in lines:
                if not re.match(rf"^{re.escape(var_name)}\s*=", line.strip()):
                    new_lines.append(line)
            
            if len(new_lines) < len(lines):
                file_path.write_text("\n".join(new_lines) + "\n")
                return True
        except Exception:
            pass
        
        return False
    
    def _fix_forbidden_pattern(self, issue: Issue) -> bool:
        """Replace forbidden pattern (e.g., localhost -> production URL)"""
        if not issue.file:
            return False
        
        file_path = self.workspace / issue.file
        if not file_path.exists():
            return False
        
        # Extract forbidden pattern from message
        match = re.search(r"pattern '([^']+)'", issue.message)
        if not match:
            return False
        
        forbidden = match.group(1)
        
        try:
            content = file_path.read_text()
            
            # Determine replacement based on context
            if forbidden == "localhost":
                replacement = self._get_production_replacement(file_path)
            elif forbidden == "127.0.0.1":
                replacement = self._get_production_replacement(file_path)
            else:
                return False
            
            if not replacement:
                return False
            
            # Replace in content
            new_content = content.replace(forbidden, replacement)
            
            if new_content != content:
                file_path.write_text(new_content)
                return True
        except Exception:
            pass
        
        return False
    
    def _get_production_replacement(self, file_path: Path) -> Optional[str]:
        """Get production replacement URL for localhost"""
        # Try to find production URL in same file or sibling files
        try:
            content = file_path.read_text()
            
            # Look for production-like URLs in same file
            urls = re.findall(r'https?://[^\s"\'<>]+', content)
            for url in urls:
                if "prod" in url or "production" in url:
                    parsed = self._extract_base_url(url)
                    if parsed:
                        return parsed
            
            # Check sibling .env.production files
            for env_file in file_path.parent.glob(".env.production*"):
                try:
                    env_content = env_file.read_text()
                    for line in env_content.splitlines():
                        if "=" in line:
                            key, value = line.split("=", 1)
                            value = value.strip().strip('"\'')
                            if self._looks_like_url(value) and ("prod" in value or "production" in value):
                                return self._extract_base_url(value)
                except Exception:
                    pass
        except Exception:
            pass
        
        return None
    
    def _extract_base_url(self, url: str) -> Optional[str]:
        """Extract base URL (scheme://host) from full URL"""
        try:
            from urllib.parse import urlparse
            parsed = urlparse(url)
            if parsed.scheme and parsed.netloc:
                return f"{parsed.scheme}://{parsed.netloc}"
        except Exception:
            pass
        return None
    
    def _looks_like_url(self, value: str) -> bool:
        try:
            from urllib.parse import urlparse
            parsed = urlparse(value)
            return bool(parsed.scheme and parsed.netloc)
        except Exception:
            return False
    
    def _fix_duplicate_keys(self, issue: Issue) -> bool:
        """Consolidate duplicate keys - keep first occurrence, comment others"""
        if not issue.context or "files" not in issue.context:
            return False
        
        files = issue.context["files"]
        if len(files) < 2:
            return False
        
        # Extract key name
        match = re.search(r"key '([^']+)'", issue.message)
        if not match:
            return False
        
        key = match.group(1)
        
        try:
            # Keep in first file, comment out in others
            first_file = Path(files[0])
            if not first_file.exists():
                return False
            
            for file_str in files[1:]:
                file_path = Path(file_str)
                if not file_path.exists():
                    continue
                
                content = file_path.read_text()
                lines = content.splitlines()
                
                # Comment out the duplicate line
                new_lines = []
                for line in lines:
                    if re.match(rf"^{re.escape(key)}\s*=", line.strip()):
                        new_lines.append(f"# {line}  # DUPLICATE - consolidated in {first_file.name}")
                    else:
                        new_lines.append(line)
                
                file_path.write_text("\n".join(new_lines) + "\n")
            
            return True
        except Exception:
            pass
        
        return False
    
    def _fix_jage_version(self, issue: Issue) -> bool:
        """Suggest jage version bump (can't auto-apply without user intent)"""
        # This is a suggestion, not an auto-fix
        # Would run: jage push --bump minor
        return False
    
    def preview_fixes(self, issues: List[Issue]) -> List[Dict]:
        """Preview what fixes would be applied"""
        previews = []
        
        for issue in issues:
            if not issue.auto_fixable or issue.severity == "critical":
                continue
            
            preview = {
                "rule_id": issue.rule_id,
                "message": issue.message,
                "file": issue.file,
                "action": self._get_fix_action(issue),
            }
            previews.append(preview)
        
        return previews
    
    def _get_fix_action(self, issue: Issue) -> str:
        """Get human-readable fix action"""
        if issue.rule_id == "ENV002":
            return f"Remove unused variable from {issue.file}"
        elif issue.rule_id == "ENV004":
            return f"Replace forbidden pattern in {issue.file}"
        elif issue.rule_id == "ENV009":
            return f"Consolidate duplicate keys (keep in first file)"
        elif issue.rule_id == "ENV010":
            return "Run 'jage push' to record semantic version bump"
        return "Unknown fix"