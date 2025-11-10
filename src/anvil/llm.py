from __future__ import annotations
import os
from typing import List, Dict

MODE = os.environ.get("ANVIL_LLM_MODE", "mock").lower()
MODEL_ID = os.environ.get("MODEL_ID", "gpt-oss-20b")
BASE_URL = os.environ.get("LM_STUDIO_BASE_URL", "http://localhost:1234/v1")
API_KEY = os.environ.get("LM_API_KEY", "lm-studio")

class LLM:
    def __init__(self, provider: str | None = None, config: Dict[str, str] | None = None):
        if provider is None:
            self.mode = MODE
            self.provider = "local" if self.mode == "local" else "mock"
        else:
            self.mode = "configured"
            self.provider = provider
        
        self.config = config or {}
        self.client = None
        
        if self.provider == "mock":
            return
        
        if self.provider == "local":
            base_url = self.config.get("base_url", BASE_URL)
            api_key = self.config.get("api_key", API_KEY)
            try:
                from openai import OpenAI
                self.client = OpenAI(base_url=base_url, api_key=api_key)
            except Exception as ex:
                raise RuntimeError("Local mode requires OpenAI client library.") from ex
        
        elif self.provider == "openai":
            api_key = self.config.get("api_key", "")
            if not api_key:
                raise ValueError("OpenAI provider requires an API key")
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=api_key)
            except Exception as ex:
                raise RuntimeError("OpenAI provider requires OpenAI client library.") from ex
        
        elif self.provider == "anthropic":
            api_key = self.config.get("api_key", "")
            if not api_key:
                raise ValueError("Anthropic provider requires an API key")
            try:
                from anthropic import Anthropic
                self.client = Anthropic(api_key=api_key)
            except Exception as ex:
                raise RuntimeError("Anthropic provider requires anthropic library. Install with: pip install anthropic") from ex
        
        elif self.provider == "custom":
            base_url = self.config.get("base_url", "")
            api_key = self.config.get("api_key", "")
            if not base_url:
                raise ValueError("Custom provider requires a base URL")
            try:
                from openai import OpenAI
                self.client = OpenAI(base_url=base_url, api_key=api_key or "custom")
            except Exception as ex:
                raise RuntimeError("Custom provider requires OpenAI client library.") from ex

    def complete(self, messages: List[Dict], max_tokens: int = 1024, temperature: float = 0.2) -> str:
        if self.provider == "mock":
            user = next((m for m in messages if m.get("role") == "user"), {"content":""})
            content = (user.get("content") or "").lower()
            if ("unified diff" in content) or ("---" in content and "+++" in content):
                return """--- a/README.md
+++ b/README.md
@@
-# Placeholder
+# Placeholder (patched by ANVIL mock)
""".strip()
            return "OK (mock). Provide failing test log or objective to proceed."
        
        if self.provider == "anthropic":
            anthropic_messages = []
            system_msg = ""
            
            for msg in messages:
                if msg.get("role") == "system":
                    system_msg = msg.get("content", "")
                else:
                    anthropic_messages.append({
                        "role": msg.get("role"),
                        "content": msg.get("content", "")
                    })
            
            model = self.config.get("model", "claude-3-5-sonnet-20241022")
            
            kwargs = {
                "model": model,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "messages": anthropic_messages
            }
            
            if system_msg:
                kwargs["system"] = system_msg
            
            resp = self.client.messages.create(**kwargs)
            return resp.content[0].text
        
        model = self.config.get("model", MODEL_ID)
        
        resp = self.client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content
    
    def chat(self, messages: List[Dict], max_tokens: int = 1024, temperature: float = 0.2) -> str:
        return self.complete(messages, max_tokens, temperature)
