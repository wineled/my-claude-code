# -*- coding: utf-8 -*-
"""
AI Agent 核心
"""
from typing import List, Dict, Optional
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from .llm_client import BaseLLMClient, create_llm_client
from .tools import CodeTools, ProjectTools

console = Console()


class CodeAgent:
    """
    代码 Agent - 理解和生成代码
    """
    
    SYSTEM_PROMPT = """你是一个专业的编程助手，可以帮助用户：
1. 生成代码
2. 分析代码
3. 重构代码
4. 生成文档
5. 编写测试
6. 解答编程问题

请根据用户的需求提供专业、准确、实用的帮助。
回答时请使用中文，代码示例要完整可运行。"""
    
    def __init__(self, llm_client: BaseLLMClient = None, verbose: bool = True):
        self.llm_client = llm_client or create_llm_client()
        self.verbose = verbose
        self.conversation_history: List[Dict] = []
    
    def chat(self, message: str) -> str:
        """
        对话
        
        Args:
            message: 用户消息
            
        Returns:
            AI 响应
        """
        # 添加用户消息
        self.conversation_history.append({
            "role": "user",
            "content": message
        })
        
        # 调用 LLM
        try:
            response = self.llm_client.chat_with_system(
                system=self.SYSTEM_PROMPT,
                messages=self.conversation_history
            )
            
            # 添加助手响应
            self.conversation_history.append({
                "role": "assistant",
                "content": response
            })
            
            return response
        except Exception as e:
            return f"错误: {str(e)}"
    
    def generate_code(self, prompt: str, language: str = "Python") -> str:
        """生成代码"""
        message = f"""请用 {language} 编写代码：

{prompt}

要求：
1. 代码完整可运行
2. 包含必要的注释
3. 遵循最佳实践
4. 如果有依赖，请列出"""
        
        return self.chat(message)
    
    def analyze_code(self, code: str) -> str:
        """分析代码"""
        # 先用工具分析
        analysis = CodeTools.analyze_code(code)
        
        message = f"""请分析以下代码：

```
{code}
```

初步统计：
- 总行数: {analysis['total_lines']}
- 代码行数: {analysis['code_lines']}
- 函数数: {analysis['functions']}
- 类数: {analysis['classes']}

请提供：
1. 代码功能说明
2. 代码质量评估
3. 潜在问题
4. 改进建议"""
        
        return self.chat(message)
    
    def refactor_code(self, code: str, requirements: str = "") -> str:
        """重构代码"""
        message = f"""请重构以下代码：

```
{code}
```

重构要求：{requirements or '提高可读性、性能和代码质量'}

请提供：
1. 重构后的代码
2. 改动说明
3. 改进效果"""
        
        return self.chat(message)
    
    def generate_tests(self, code: str, framework: str = "pytest") -> str:
        """生成测试"""
        message = f"""请为以下代码生成单元测试：

```
{code}
```

测试框架: {framework}

要求：
1. 测试覆盖所有功能
2. 包含边界测试
3. 包含异常测试
4. 使用 {framework} 最佳实践"""
        
        return self.chat(message)
    
    def generate_docs(self, code: str) -> str:
        """生成文档"""
        message = f"""请为以下代码生成文档：

```
{code}
```

要求：
1. 功能说明
2. 使用方法
3. 参数说明
4. 返回值说明
5. 示例代码"""
        
        return self.chat(message)
    
    def explain_code(self, code: str) -> str:
        """解释代码"""
        message = f"""请解释以下代码：

```
{code}
```

请详细说明：
1. 代码功能
2. 工作原理
3. 关键算法/逻辑
4. 可能的优化点"""
        
        return self.chat(message)
    
    def fix_bug(self, code: str, error: str = "") -> str:
        """修复 bug"""
        message = f"""请修复以下代码的问题：

```
{code}
```

错误信息：
{error}

请提供：
1. 问题分析
2. 修复后的代码
3. 防止再次发生的建议"""
        
        return self.chat(message)
    
    def clear_history(self):
        """清空对话历史"""
        self.conversation_history = []
    
    def get_history(self) -> List[Dict]:
        """获取对话历史"""
        return self.conversation_history
