# -*- coding: utf-8 -*-
"""
命令行入口
"""
import os
import sys
from typing import Optional
import click
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.markdown import Markdown
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from dotenv import load_dotenv

from .agent import CodeAgent
from .llm_client import create_llm_client
from .tools import CodeTools, ProjectTools
from . import __version__

console = Console()

# 加载环境变量
load_dotenv()


def print_banner():
    """打印欢迎信息"""
    banner = """
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║   my-claude-code - AI 编程助手 v1.0.0                    ║
║                                                           ║
║   支持: 代码生成 | 代码分析 | 重构 | 文档 | 测试        ║
║                                                           ║
║   输入 help 查看帮助，quit 退出                          ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
"""
    console.print(banner, style="cyan")


def print_help():
    """打印帮助信息"""
    help_text = """
## 可用命令

### 基础命令
- `help` - 显示帮助
- `quit` / `exit` - 退出程序
- `clear` - 清空对话历史
- `history` - 查看对话历史

### 代码命令
- `generate <描述>` - 生成代码
- `analyze <文件路径>` - 分析代码文件
- `refactor <文件路径>` - 重构代码
- `test <文件路径>` - 生成测试
- `doc <文件路径>` - 生成文档
- `explain <代码>` - 解释代码
- `fix <文件路径>` - 修复 bug

### 项目命令
- `structure` - 显示项目结构
- `stats` - 显示代码统计
- `find <关键词>` - 搜索文件

### 示例
```
You: 帮我写一个 FastAPI 用户认证模块
You: analyze app/main.py
You: refactor src/utils.py
You: generate 一个排序算法
```
"""
    console.print(Panel(Markdown(help_text), border_style="green"))


def interactive_mode(agent: CodeAgent):
    """交互模式"""
    print_banner()
    
    # 创建 prompt session
    history_file = os.path.expanduser("~/.my_claude_code_history")
    session = PromptSession(history=FileHistory(history_file))
    
    while True:
        try:
            # 获取用户输入
            user_input = session.prompt("\nYou: ").strip()
            
            if not user_input:
                continue
            
            # 处理命令
            if user_input.lower() in ['quit', 'exit', 'q']:
                console.print("\n[green]再见！[/green]")
                break
            
            elif user_input.lower() == 'help':
                print_help()
                continue
            
            elif user_input.lower() == 'clear':
                agent.clear_history()
                console.print("[green]对话历史已清空[/green]")
                continue
            
            elif user_input.lower() == 'history':
                history = agent.get_history()
                for i, msg in enumerate(history, 1):
                    role = "You" if msg["role"] == "user" else "AI"
                    console.print(f"[dim]{i}. {role}:[/dim] {msg['content'][:50]}...")
                continue
            
            elif user_input.lower() == 'structure':
                structure = ProjectTools.get_project_structure()
                console.print(Panel(structure, title="项目结构", border_style="cyan"))
                continue
            
            elif user_input.lower() == 'stats':
                stats = ProjectTools.count_lines()
                stats_text = f"""
总文件数: {stats['total_files']}
总行数: {stats['total_lines']}
代码行数: {stats['code_lines']}
注释行数: {stats['comment_lines']}
空白行数: {stats['blank_lines']}
"""
                console.print(Panel(stats_text.strip(), title="代码统计", border_style="cyan"))
                continue
            
            elif user_input.lower().startswith('find '):
                keyword = user_input[5:].strip()
                files = ProjectTools.find_files(keyword)
                if files:
                    console.print("[green]找到的文件:[/green]")
                    for f in files[:10]:
                        console.print(f"  - {f}")
                else:
                    console.print("[yellow]未找到匹配的文件[/yellow]")
                continue
            
            elif user_input.lower().startswith('analyze '):
                filepath = user_input[8:].strip()
                if os.path.exists(filepath):
                    code = CodeTools.read_file(filepath)
                    result = agent.analyze_code(code)
                    console.print(Panel(result, title="代码分析", border_style="cyan"))
                else:
                    console.print(f"[red]文件不存在: {filepath}[/red]")
                continue
            
            elif user_input.lower().startswith('refactor '):
                filepath = user_input[9:].strip()
                if os.path.exists(filepath):
                    code = CodeTools.read_file(filepath)
                    result = agent.refactor_code(code)
                    console.print(Panel(result, title="重构建议", border_style="yellow"))
                else:
                    console.print(f"[red]文件不存在: {filepath}[/red]")
                continue
            
            elif user_input.lower().startswith('test '):
                filepath = user_input[5:].strip()
                if os.path.exists(filepath):
                    code = CodeTools.read_file(filepath)
                    result = agent.generate_tests(code)
                    console.print(Panel(result, title="生成的测试", border_style="green"))
                else:
                    console.print(f"[red]文件不存在: {filepath}[/red]")
                continue
            
            elif user_input.lower().startswith('doc '):
                filepath = user_input[4:].strip()
                if os.path.exists(filepath):
                    code = CodeTools.read_file(filepath)
                    result = agent.generate_docs(code)
                    console.print(Panel(Markdown(result), title="生成的文档", border_style="blue"))
                else:
                    console.print(f"[red]文件不存在: {filepath}[/red]")
                continue
            
            elif user_input.lower().startswith('generate '):
                prompt = user_input[9:].strip()
                result = agent.generate_code(prompt)
                console.print(Panel(result, title="生成的代码", border_style="green"))
                continue
            
            # 普通对话
            else:
                console.print("\n[bold cyan]AI:[/bold cyan]")
                result = agent.chat(user_input)
                console.print(result)
        
        except KeyboardInterrupt:
            console.print("\n[yellow]使用 quit 或 exit 退出[/yellow]")
            continue
        
        except EOFError:
            console.print("\n[green]再见！[/green]")
            break


# CLI 命令
@click.group()
@click.version_option(version=__version__)
def cli():
    """my-claude-code - AI 编程助手"""
    pass


@cli.command()
@click.option('--provider', '-p', help='LLM 提供商 (openai/anthropic/local)')
@click.option('--model', '-m', help='模型名称')
@click.option('--verbose', '-v', is_flag=True, help='详细输出')
def chat(provider: str, model: str, verbose: bool):
    """启动交互式对话"""
    try:
        llm_client = create_llm_client(provider=provider, model=model)
        agent = CodeAgent(llm_client=llm_client, verbose=verbose)
        interactive_mode(agent)
    except Exception as e:
        console.print(f"[red]错误: {str(e)}[/red]")


@cli.command()
@click.argument('prompt')
@click.option('--provider', '-p', help='LLM 提供商')
@click.option('--model', '-m', help='模型名称')
@click.option('--output', '-o', help='输出文件')
def generate(prompt: str, provider: str, model: str, output: str):
    """生成代码"""
    try:
        llm_client = create_llm_client(provider=provider, model=model)
        agent = CodeAgent(llm_client=llm_client)
        result = agent.generate_code(prompt)
        
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                f.write(result)
            console.print(f"[green]已保存到: {output}[/green]")
        else:
            console.print(Panel(result, title="生成的代码", border_style="green"))
    except Exception as e:
        console.print(f"[red]错误: {str(e)}[/red]")


@cli.command()
@click.argument('file')
@click.option('--provider', '-p', help='LLM 提供商')
@click.option('--model', '-m', help='模型名称')
def analyze(file: str, provider: str, model: str):
    """分析代码文件"""
    try:
        code = CodeTools.read_file(file)
        llm_client = create_llm_client(provider=provider, model=model)
        agent = CodeAgent(llm_client=llm_client)
        result = agent.analyze_code(code)
        console.print(Panel(result, title="代码分析", border_style="cyan"))
    except Exception as e:
        console.print(f"[red]错误: {str(e)}[/red]")


@cli.command()
@click.argument('file')
@click.option('--output', '-o', help='输出文件')
def tests(file: str, output: str):
    """生成测试"""
    try:
        code = CodeTools.read_file(file)
        agent = CodeAgent()
        result = agent.generate_tests(code)
        
        if output:
            with open(output, 'w', encoding='utf-8') as f:
                f.write(result)
            console.print(f"[green]已保存到: {output}[/green]")
        else:
            console.print(Panel(result, title="生成的测试", border_style="green"))
    except Exception as e:
        console.print(f"[red]错误: {str(e)}[/red]")


def main():
    """主入口"""
    # 如果没有参数，启动交互模式
    if len(sys.argv) == 1:
        try:
            agent = CodeAgent()
            interactive_mode(agent)
        except Exception as e:
            console.print(f"[red]错误: {str(e)}[/red]")
            console.print("[yellow]提示: 请确保已配置 API Key[/yellow]")
    else:
        cli()


if __name__ == '__main__':
    main()
