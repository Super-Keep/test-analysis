"""
工具定义 - Agent 可以调用的能力
Agent 的核心思想：LLM 本身不能执行操作，但可以决定调用哪个工具
"""
import os
import json
import math
from datetime import datetime


# 工具注册表 - Agent 通过这个知道自己有哪些能力
TOOLS = {}


def tool(name: str, description: str):
    """装饰器：注册一个工具供 Agent 使用"""
    def decorator(func):
        TOOLS[name] = {
            "name": name,
            "description": description,
            "function": func,
        }
        return func
    return decorator


@tool("list_files", "列出指定目录下的文件和文件夹")
def list_files(path: str = ".") -> str:
    try:
        items = os.listdir(path)
        result = []
        for item in items:
            full = os.path.join(path, item)
            kind = "📁" if os.path.isdir(full) else "📄"
            size = os.path.getsize(full) if os.path.isfile(full) else 0
            result.append(f"  {kind} {item} ({size} bytes)" if size else f"  {kind} {item}/")
        return f"目录 [{path}] 内容:\n" + "\n".join(result) if result else f"目录 [{path}] 为空"
    except Exception as e:
        return f"错误: {e}"


@tool("read_file", "读取文件内容")
def read_file(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read(2000)
        return f"文件 [{path}] 内容:\n{content}"
    except Exception as e:
        return f"错误: {e}"


@tool("write_file", "写入内容到文件")
def write_file(path: str, content: str) -> str:
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return f"成功写入文件 [{path}] ({len(content)} 字符)"
    except Exception as e:
        return f"错误: {e}"


@tool("calculate", "执行数学计算")
def calculate(expression: str) -> str:
    try:
        allowed = {"abs": abs, "round": round, "min": min, "max": max,
                    "sqrt": math.sqrt, "pow": pow, "pi": math.pi, "e": math.e}
        result = eval(expression, {"__builtins__": {}}, allowed)
        return f"计算结果: {expression} = {result}"
    except Exception as e:
        return f"计算错误: {e}"


@tool("get_time", "获取当前日期和时间")
def get_time() -> str:
    now = datetime.now()
    return f"当前时间: {now.strftime('%Y-%m-%d %H:%M:%S')} (星期{'一二三四五六日'[now.weekday()]})"


@tool("search_in_files", "在指定目录中搜索包含关键词的文件")
def search_in_files(directory: str = ".", keyword: str = "") -> str:
    results = []
    try:
        for root, _, files in os.walk(directory):
            for fname in files:
                fpath = os.path.join(root, fname)
                try:
                    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                        for i, line in enumerate(f, 1):
                            if keyword.lower() in line.lower():
                                results.append(f"  {fpath}:{i}: {line.strip()[:80]}")
                                if len(results) >= 10:
                                    return f"搜索 '{keyword}' 结果 (前10条):\n" + "\n".join(results)
                except:
                    pass
        return f"搜索 '{keyword}' 结果 ({len(results)}条):\n" + "\n".join(results) if results else f"未找到包含 '{keyword}' 的内容"
    except Exception as e:
        return f"搜索错误: {e}"
