from __future__ import annotations
import json
import os
from pathlib import Path
from typing import Dict, Any

DEFAULT_SETTINGS = {
    "provider": "local",
    "local": {
        "base_url": "http://localhost:1234/v1",
        "model": "gpt-oss-20b",
        "api_key": "lm-studio"
    },
    "openai": {
        "api_key": "",
        "model": "gpt-4o-mini",
        "base_url": "https://api.openai.com/v1"
    },
    "anthropic": {
        "api_key": "",
        "model": "claude-3-5-sonnet-20241022"
    },
    "custom": {
        "api_key": "",
        "model": "",
        "base_url": ""
    }
}

class Settings:
    def __init__(self, config_path: str | None = None):
        if config_path is None:
            config_dir = Path.home() / ".anvil"
            config_dir.mkdir(exist_ok=True)
            config_path = str(config_dir / "config.json")
            
            try:
                os.chmod(config_dir, 0o700)
                if os.path.exists(config_path):
                    os.chmod(config_path, 0o600)
            except Exception:
                pass
        
        self.config_path = config_path
        self.data = self._load()
    
    def _load(self) -> Dict[str, Any]:
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    loaded = json.load(f)
                    merged = DEFAULT_SETTINGS.copy()
                    merged.update(loaded)
                    return merged
            except Exception:
                return DEFAULT_SETTINGS.copy()
        return DEFAULT_SETTINGS.copy()
    
    def save(self) -> None:
        try:
            with open(self.config_path, 'w') as f:
                json.dump(self.data, f, indent=2)
            try:
                os.chmod(self.config_path, 0o600)
            except Exception:
                pass
        except Exception as e:
            print(f"Warning: Could not save settings: {e}")
    
    def get_provider(self) -> str:
        return self.data.get("provider", "local")
    
    def set_provider(self, provider: str) -> None:
        self.data["provider"] = provider
        self.save()
    
    def get_provider_config(self, provider: str | None = None) -> Dict[str, str]:
        if provider is None:
            provider = self.get_provider()
        return self.data.get(provider, {})
    
    def update_provider_config(self, provider: str, config: Dict[str, str]) -> None:
        if provider not in self.data:
            self.data[provider] = {}
        self.data[provider].update(config)
        self.save()
