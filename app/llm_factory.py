import os
import requests

class LLMFactory:
    @staticmethod
    def generate(prompt: str, provider: str = "groq") -> str:
        if provider == "groq":
            return LLMFactory._call_groq(prompt)
        elif provider == "ollama":
            return LLMFactory._call_ollama(prompt)
        else:
            return "Error: Unknown LLM provider specified."

    @staticmethod
    def _call_groq(prompt: str) -> str:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return "Error: GROQ_API_KEY environment variable is missing."
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        # llama-3.1-8b-instant
        # llama-3.3-70b-versatile
        # openai/gpt-oss-120b
        payload = {
            "model": "groq/compound", 
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.00001 
        }
        
        try:
            response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload)
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"]
        except Exception as e:
            return f"Groq API Error: {e}"

    @staticmethod
    def _call_ollama(prompt: str) -> str:
        payload = {
            "model": "qwen2.5-coder:1.5b",
            "prompt": prompt,
            "stream": False
        }
        try:
            response = requests.post("http://host.docker.internal:11434/api/generate", json=payload)
            response.raise_for_status()
            return response.json().get("response", "Error: No response.")
        except Exception as e:
            return f"Local LLM Error: {e}"