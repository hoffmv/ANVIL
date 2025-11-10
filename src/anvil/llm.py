from __future__ import annotations
import os
from typing import List, Dict

MODE = os.environ.get("ANVIL_LLM_MODE", "mock").lower()
MODEL_ID = os.environ.get("MODEL_ID", "gpt-oss-20b")
BASE_URL = os.environ.get("LM_STUDIO_BASE_URL", "http://localhost:1234/v1")
API_KEY = os.environ.get("LM_API_KEY", "lm-studio")

class LLM:
    def __init__(self):
        self.mode = MODE
        if self.mode == "local":
            try:
                from openai import OpenAI
                self.client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
            except Exception as ex:
                raise RuntimeError("Local mode requires LM Studio/OpenAI client.") from ex
        else:
            self.client = None

    def complete(self, messages: List[Dict], max_tokens: int = 1024, temperature: float = 0.2) -> str:
        if self.mode == "mock":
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
        from openai import OpenAI
        client = OpenAI(base_url=BASE_URL, api_key=API_KEY)
        resp = client.chat.completions.create(
            model=MODEL_ID,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content
