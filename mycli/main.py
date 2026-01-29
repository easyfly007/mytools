#!/usr/bin/env python3
"""
一个类似 Claude Code 的交互式 CLI 示例
使用 Typer + Rich + Prompt Toolkit 构建
"""

import typer
from typing import Optional
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.styles import Style
import os

# 初始化
app = typer.Typer(
    name="mycli",
    help="一个类似 Claude Code 的交互式 CLI 工具",
    add_completion=False,
)
console = Console()

# Prompt Toolkit 样式
prompt_style = Style.from_dict({
    'prompt': '#00aa00 bold',  # 绿色提示符
})


def display_welcome():
    """显示欢迎信息"""
    welcome_text = """
# 🚀 MyCLI - 交互式命令行工具

欢迎使用！输入命令开始，输入 `help` 查看帮助，`exit` 退出。

**快捷键：**
- `↑/↓` 浏览历史命令
- `Ctrl+C` 取消当前输入
- `Ctrl+D` 退出程序
    """
    console.print(Panel(Markdown(welcome_text), border_style="blue"))


def display_help():
    """显示帮助信息"""
    table = Table(title="可用命令", show_header=True, header_style="bold magenta")
    table.add_column("命令", style="cyan")
    table.add_column("描述")
    table.add_column("示例", style="dim")
    
    commands = [
        ("help", "显示此帮助信息", "help"),
        ("echo <text>", "回显输入的文本", "echo hello world"),
        ("code <lang>", "输入并高亮显示代码", "code python"),
        ("calc <expr>", "计算数学表达式", "calc 2 + 3 * 4"),
        ("clear", "清屏", "clear"),
        ("exit / quit", "退出程序", "exit"),
    ]
    
    for cmd, desc, example in commands:
        table.add_row(cmd, desc, example)
    
    console.print(table)


def handle_code_input(language: str):
    """处理多行代码输入"""
    console.print(f"[dim]输入 {language} 代码（输入空行结束）：[/dim]")
    
    lines = []
    while True:
        try:
            line = input()
            if line == "":
                break
            lines.append(line)
        except EOFError:
            break
    
    code = "\n".join(lines)
    if code:
        syntax = Syntax(code, language, theme="monokai", line_numbers=True)
        console.print(Panel(syntax, title=f"[bold]{language}[/bold]", border_style="green"))


def handle_calc(expression: str):
    """安全计算数学表达式"""
    try:
        # 只允许基本数学运算
        allowed_chars = set("0123456789+-*/.() ")
        if not all(c in allowed_chars for c in expression):
            console.print("[red]错误：只支持基本数学运算[/red]")
            return
        
        result = eval(expression)  # 在受限环境下使用
        console.print(f"[green]结果：[bold]{result}[/bold][/green]")
    except Exception as e:
        console.print(f"[red]计算错误：{e}[/red]")


def process_command(user_input: str) -> bool:
    """
    处理用户输入的命令
    返回 False 表示退出程序
    """
    user_input = user_input.strip()
    
    if not user_input:
        return True
    
    parts = user_input.split(maxsplit=1)
    cmd = parts[0].lower()
    args = parts[1] if len(parts) > 1 else ""
    
    if cmd in ("exit", "quit"):
        console.print("[yellow]再见！👋[/yellow]")
        return False
    
    elif cmd == "help":
        display_help()
    
    elif cmd == "clear":
        os.system("clear" if os.name != "nt" else "cls")
    
    elif cmd == "echo":
        if args:
            console.print(Panel(args, title="Echo", border_style="cyan"))
        else:
            console.print("[dim]用法：echo <text>[/dim]")
    
    elif cmd == "code":
        lang = args if args else "python"
        handle_code_input(lang)
    
    elif cmd == "calc":
        if args:
            handle_calc(args)
        else:
            console.print("[dim]用法：calc <expression>[/dim]")
    
    else:
        # 未知命令 - 可以在这里接入 AI
        console.print(f"[yellow]未知命令：{cmd}[/yellow]")
        console.print("[dim]输入 help 查看可用命令[/dim]")
    
    return True


def interactive_loop():
    """主交互循环 - 使用 prompt_toolkit 实现高级输入"""
    
    # 创建历史文件目录
    history_file = os.path.expanduser("~/.mycli_history")
    
    # 创建 prompt session，支持历史记录和自动建议
    session = PromptSession(
        history=FileHistory(history_file),
        auto_suggest=AutoSuggestFromHistory(),
        style=prompt_style,
    )
    
    display_welcome()
    
    while True:
        try:
            # 使用 prompt_toolkit 的高级输入
            user_input = session.prompt(
                [('class:prompt', '❯ ')],  # 自定义提示符
                multiline=False,
            )
            
            if not process_command(user_input):
                break
                
        except KeyboardInterrupt:
            console.print("\n[dim]使用 exit 退出程序[/dim]")
            continue
        except EOFError:
            console.print("\n[yellow]再见！👋[/yellow]")
            break


# ============ Typer 命令定义 ============

@app.command()
def run():
    """启动交互式 CLI"""
    interactive_loop()


@app.command()
def version():
    """显示版本信息"""
    console.print("[bold blue]MyCLI[/bold blue] version [green]0.1.0[/green]")


@app.command()
def echo(
    text: str = typer.Argument(..., help="要回显的文本"),
    uppercase: bool = typer.Option(False, "--upper", "-u", help="转换为大写"),
):
    """回显输入的文本（非交互模式）"""
    output = text.upper() if uppercase else text
    console.print(Panel(output, title="Echo", border_style="cyan"))


@app.command()
def calc(
    expression: str = typer.Argument(..., help="数学表达式"),
):
    """计算数学表达式（非交互模式）"""
    handle_calc(expression)


# ============ 入口点 ============

def main():
    """程序入口"""
    app()


if __name__ == "__main__":
    main()
