# -*- coding: utf-8 -*-
"""
LLM 客户端 - 支持 OpenAI / Anthropic / 本地模型
"""
import os
from typing import List, Dict, Optional
from abc import ABC, abstractmethod


class BaseLLMClient(ABC):
    """LLM 客户端基类"""
    
    @abstractmethod
    def chat(self, messages: List[Dict], **kwargs) -> str:
        """发送对话请求"""
        pass
    
    @abstractmethod
    def chat_with_system(self, system: str, messages: List[Dict], **kwargs) -> str:
        """带系统提示的对话"""
        pass


class OpenAIClient(BaseLLMClient):
    """OpenAI 客户端"""
    
    def __init__(self, api_key: str, model: str = "gpt-4o", base_url: str = None):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url
        self._client = None
    
    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.base_url
                )
            except ImportError:
                raise ImportError("请安装 openai: pip install openai")
        return self._client
    
    def chat(self, messages: List[Dict], **kwargs) -> str:
        client = self._get_client()
        response = client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=kwargs.get("temperature", 0.7),
            max_tokens=kwargs.get("max_tokens", 4096),
        )
        return response.choices[0].message.content
    
    def chat_with_system(self, system: str, messages: List[Dict], **kwargs) -> str:
        full_messages = [{"role": "system", "content": system}] + messages
        return self.chat(full_messages, **kwargs)


class AnthropicClient(BaseLLMClient):
    """Anthropic 客户端"""
    
    def __init__(self, api_key: str, model: str = "claude-3-5-sonnet-20241022"):
        self.api_key = api_key
        self.model = model
        self._client = None
    
    def _get_client(self):
        if self._client is None:
            try:
                import anthropic
                self._client = anthropic.Anthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError("请安装 anthropic: pip install anthropic")
        return self._client
    
    def chat(self, messages: List[Dict], **kwargs) -> str:
        return self.chat_with_system("", messages, **kwargs)
    
    def chat_with_system(self, system: str, messages: List[Dict], **kwargs) -> str:
        client = self._get_client()
        response = client.messages.create(
            model=self.model,
            max_tokens=kwargs.get("max_tokens", 4096),
            system=system if system else None,
            messages=messages,
        )
        return response.content[0].text


class LocalLLMClient(BaseLLMClient):
    """本地模型客户端 (Ollama)"""
    
    def __init__(self, model: str = "qwen2.5", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url
    
    def chat(self, messages: List[Dict], **kwargs) -> str:
        import requests
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False
        }
        response = requests.post(url, json=payload, timeout=120)
        data = response.json()
        return data.get("message", {}).get("content", "")
    
    def chat_with_system(self, system: str, messages: List[Dict], **kwargs) -> str:
        full_messages = [{"role": "system", "content": system}] + messages
        return self.chat(full_messages, **kwargs)


def create_llm_client(
    provider: str = None,
    model: str = None,
    api_key: str = None,
    base_url: str = None
) -> BaseLLMClient:
    """
    创建 LLM 客户端
    
    Args:
        provider: 提供商 (openai, anthropic, local)
        model: 模型名称
        api_key: API Key
        base_url: 基础 URL
        
    Returns:
        LLM 客户端实例
    """
    # 从环境变量读取
    provider = provider or os.getenv("LLM_PROVIDER", "openai")
    model = model or os.getenv("LLM_MODEL", "gpt-4o")
    api_key = api_key or os.getenv("LLM_API_KEY", "")
    base_url = base_url or os.getenv("LLM_BASE_URL", "")
    
    if provider == "openai":
        return OpenAIClient(api_key=api_key, model=model, base_url=base_url or None)
    elif provider == "anthropic":
        return AnthropicClient(api_key=api_key, model=model)
    elif provider == "local":
        return LocalLLMClient(model=model, base_url=base_url or "http://localhost:11434")
    else:
        raise ValueError(f"不支持的 provider: {provider}")
