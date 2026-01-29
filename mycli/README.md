# 构建类似 Claude Code 的交互式 CLI 教程

## 架构概览

```
┌─────────────────────────────────────────────────────────┐
│                      用户输入                            │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│              Prompt Toolkit (交互式输入)                  │
│  - 命令历史 (↑/↓ 浏览)                                   │
│  - 自动补全                                              │
│  - 多行输入                                              │
│  - 快捷键支持                                            │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│                 Typer (命令解析)                         │
│  - 基于类型注解的参数解析                                 │
│  - 自动生成 --help                                       │
│  - 子命令支持                                            │
└─────────────────────────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────┐
│              Rich Console (美化输出)                     │
│  - 彩色文本                                              │
│  - Markdown 渲染                                         │
│  - 代码高亮                                              │
│  - 表格/面板                                             │
│  - 进度条/Spinner                                        │
└─────────────────────────────────────────────────────────┘
```

## 核心概念详解

### 1. Typer - 命令行框架

```python
import typer
from typing import Optional

app = typer.Typer()

# 基本命令
@app.command()
def hello(name: str):
    """向某人打招呼"""
    print(f"Hello {name}!")

# 带选项的命令
@app.command()
def greet(
    name: str = typer.Argument(..., help="名字"),
    formal: bool = typer.Option(False, "--formal", "-f", help="使用正式称呼"),
    times: int = typer.Option(1, "--times", "-t", help="重复次数"),
):
    """带选项的问候"""
    greeting = f"您好，{name}先生/女士" if formal else f"嗨，{name}"
    for _ in range(times):
        print(greeting)

if __name__ == "__main__":
    app()
```

**Typer 核心特性：**
- `typer.Argument()` - 位置参数
- `typer.Option()` - 可选参数（--flag 或 -f）
- 类型注解自动转换和验证
- 自动生成帮助文档

### 2. Rich - 终端美化

```python
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich.progress import track
import time

console = Console()

# 彩色文本
console.print("[bold red]错误[/bold red]: 出了问题")
console.print("[green]成功[/green]: 操作完成")

# Markdown 渲染
md = Markdown("# 标题\n- 列表项1\n- 列表项2")
console.print(md)

# 代码高亮
code = '''
def hello():
    print("Hello, World!")
'''
syntax = Syntax(code, "python", theme="monokai", line_numbers=True)
console.print(syntax)

# 面板
console.print(Panel("重要信息", title="提示", border_style="blue"))

# 表格
table = Table(title="用户列表")
table.add_column("ID", style="cyan")
table.add_column("名字", style="green")
table.add_row("1", "Alice")
table.add_row("2", "Bob")
console.print(table)

# 进度条
for item in track(range(100), description="处理中..."):
    time.sleep(0.01)
```

### 3. Prompt Toolkit - 高级输入

```python
from prompt_toolkit import PromptSession
from prompt_toolkit.history import FileHistory
from prompt_toolkit.auto_suggest import AutoSuggestFromHistory
from prompt_toolkit.completion import WordCompleter
from prompt_toolkit.styles import Style

# 自定义样式
style = Style.from_dict({
    'prompt': '#00aa00 bold',
})

# 自动补全
completer = WordCompleter([
    'help', 'exit', 'echo', 'code', 'calc', 'clear'
], ignore_case=True)

# 创建会话
session = PromptSession(
    history=FileHistory('~/.myhistory'),      # 持久化历史
    auto_suggest=AutoSuggestFromHistory(),     # 基于历史的建议
    completer=completer,                       # 自动补全
    style=style,
)

# 主循环
while True:
    try:
        text = session.prompt('❯ ')
        print(f"你输入了: {text}")
    except KeyboardInterrupt:
        continue
    except EOFError:
        break
```

## 进阶功能

### 添加 AI 对话能力

```python
import openai  # 或其他 AI SDK

async def chat_with_ai(user_message: str) -> str:
    """与 AI 对话"""
    response = await openai.ChatCompletion.acreate(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "你是一个有帮助的助手"},
            {"role": "user", "content": user_message}
        ]
    )
    return response.choices[0].message.content

# 在命令处理中使用
def process_command(user_input: str):
    if user_input.startswith("/"):
        # 处理命令
        handle_command(user_input)
    else:
        # 发送给 AI
        with console.status("[bold green]思考中..."):
            response = asyncio.run(chat_with_ai(user_input))
        console.print(Markdown(response))
```

### 添加 Spinner/Loading 效果

```python
from rich.console import Console
from rich.spinner import Spinner
import time

console = Console()

# 方式1: status context manager
with console.status("[bold green]加载中...", spinner="dots"):
    time.sleep(3)

# 方式2: Live display
from rich.live import Live
from rich.spinner import Spinner

with Live(Spinner("dots", text="处理中..."), refresh_per_second=20):
    time.sleep(3)
```

### 多行输入（类似代码块）

```python
from prompt_toolkit import prompt
from prompt_toolkit.lexers import PygmentsLexer
from pygments.lexers.python import PythonLexer

def get_multiline_input():
    """获取多行输入，支持语法高亮"""
    print("输入代码（按 Meta+Enter 或 Esc+Enter 完成）：")
    
    text = prompt(
        '... ',
        multiline=True,
        lexer=PygmentsLexer(PythonLexer),
    )
    return text
```

## 运行示例

```bash
# 安装依赖
pip install -r requirements.txt

# 直接运行
python main.py run

# 或者安装后运行
pip install -e .
mycli run

# 非交互模式
mycli echo "Hello World" --upper
mycli calc "2 + 3 * 4"
mycli version
```

## 项目结构建议

```
mycli/
├── pyproject.toml
├── requirements.txt
├── README.md
├── src/
│   └── mycli/
│       ├── __init__.py
│       ├── main.py          # 入口点
│       ├── cli.py           # Typer 命令定义
│       ├── console.py       # Rich 输出封装
│       ├── prompt.py        # Prompt Toolkit 封装
│       ├── commands/        # 各个命令实现
│       │   ├── __init__.py
│       │   ├── chat.py
│       │   └── code.py
│       └── utils/
│           ├── __init__.py
│           └── config.py
└── tests/
    └── test_cli.py
```

## 参考资源

- [Typer 文档](https://typer.tiangolo.com/)
- [Rich 文档](https://rich.readthedocs.io/)
- [Prompt Toolkit 文档](https://python-prompt-toolkit.readthedocs.io/)
