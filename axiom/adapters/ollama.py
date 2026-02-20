import urllib.request
import json
import asyncio
from .base import BaseModelAdapter

class OllamaAdapter(BaseModelAdapter):
    def __init__(self, model: str, base_url: str = "http://localhost:11434"):
        self.model_name = model.split(":", 1)[1] if model.startswith("ollama:") else model
        self.base_url = base_url

    def generate(self, prompt: str, **kwargs) -> str:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "format": "json"
        }
        data = json.dumps(payload).encode('utf-8')
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req) as response:
                result = json.loads(response.read().decode('utf-8'))
                res_text = result.get("response", "")
                think_text = result.get("thinking", "")
                return f"{think_text}\n{res_text}"
        except Exception as e:
            return f"{{\"error\": \"Failed to connect to Ollama: {str(e)}\"}}"

    async def generate_async(self, prompt: str, **kwargs) -> str:
        return await asyncio.to_thread(self.generate, prompt, **kwargs)
