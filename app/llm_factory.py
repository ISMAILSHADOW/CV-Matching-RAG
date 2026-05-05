import os
import requests
import re

class LLMFactory:
    @staticmethod
    def generate(prompt: str, provider: str = "groq") -> str:
        if provider == "groq":
            return LLMFactory._call_groq(prompt)
        elif provider == "ollama":
            return LLMFactory._call_ollama(prompt)
        elif provider == "gemini":
            return LLMFactory._call_gemini(prompt)
        else:
            return "Error: Unknown LLM provider specified."

    @staticmethod
    def _clean_reasoning_tags(text: str) -> str:
        cleaned = re.sub(r'<thought>.*?</thought>', '', text, flags=re.DOTALL)
        cleaned = re.sub(r'<think>.*?</think>', '', cleaned, flags=re.DOTALL)
        return cleaned.strip()

    @staticmethod
    def _call_gemini(prompt: str) -> str:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return "Error: GEMINI_API_KEY environment variable is missing."
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        fallback_chain = ["gemini-2.5-flash", "gemma-4-31b-it", "gemini-3.1-flash-lite-preview"]
        
        for model in fallback_chain:
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.00001 
            }
            
            try:
                response = requests.post("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", headers=headers, json=payload)
                response.raise_for_status()
                raw_content = response.json()["choices"][0]["message"]["content"]
                return LLMFactory._clean_reasoning_tags(raw_content)
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code in [429, 413, 503]:
                    print(f"[Gemini] {model} failed with {e.response.status_code}. Falling back...")
                    continue 
                return f"Gemini HTTP Error on {model}: {e.response.text}"
            except Exception as e:
                return f"Gemini API Error: {str(e)}"
                
        return "Error: All Gemini fallback models exhausted due to rate limits or context size."

    @staticmethod
    def _call_groq(prompt: str) -> str:
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            return "Error: GROQ_API_KEY environment variable is missing."
        
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
        
        fallback_chain = ["llama-3.1-8b-instant", "mixtral-8x7b-32768", "llama-3.3-70b-versatile"]
        
        for model in fallback_chain:
            payload = {
                "model": model, 
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.00001 
            }
            
            try:
                response = requests.post("https://api.groq.com/openai/v1/chat/completions", headers=headers, json=payload)
                response.raise_for_status()
                raw_content = response.json()["choices"][0]["message"]["content"]
                return LLMFactory._clean_reasoning_tags(raw_content)
                
            except requests.exceptions.HTTPError as e:
                if e.response.status_code in [429, 413]:
                    print(f"[Groq] {model} failed with {e.response.status_code}. Falling back...")
                    continue
                return f"Groq HTTP Error on {model}: {e.response.text}"
            except Exception as e:
                return f"Groq API Error: {str(e)}"
                
        return "Error: All Groq fallback models exhausted due to rate limits or context size."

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
            raw_content = response.json().get("response", "Error: No response.")
            return LLMFactory._clean_reasoning_tags(raw_content)
        except Exception as e:
            return f"Local LLM Error: {e}"