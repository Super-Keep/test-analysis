"""
🤖 Agent 核心引擎

Agent 的本质就是一个循环:
  1. 感知 (Perceive)  - 接收用户输入 + 上下文
  2. 思考 (Think)      - LLM 分析该做什么
  3. 行动 (Act)        - 调用工具执行操作
  4. 观察 (Observe)    - 获取工具返回结果
  5. 重复 2-4 直到任务完成

这个 Demo 用规则引擎模拟 LLM 的"思考"过程，
让你理解 Agent 架构，而不需要真正的 LLM API。
"""
import json
import re
from tools import TOOLS


class Agent:
    def __init__(self, name: str = "FileAssistant", max_steps: int = 5):
        self.name = name
        self.max_steps = max_steps
        self.memory = []  # Agent 的记忆/上下文

    def think(self, user_input: str) -> list[dict]:
        """
        思考阶段：分析用户意图，决定调用哪些工具
        
        真实 Agent 中这里是 LLM 调用，输入是:
          - 系统提示词（你是谁，有哪些工具）
          - 用户消息
          - 历史对话
        LLM 返回要调用的工具和参数
        
        这里用规则引擎模拟，让你不需要 API Key 就能体验
        """
        text = user_input.lower()
        actions = []

        # 意图识别 → 工具选择（真实场景中 LLM 做这件事）
        if any(w in text for w in ["列出", "查看目录", "有什么文件", "ls", "目录"]):
            path = self._extract_path(user_input) or "."
            actions.append({"tool": "list_files", "args": {"path": path}, "reason": "用户想查看目录内容"})

        elif any(w in text for w in ["读取", "打开", "查看", "cat", "内容"]):
            path = self._extract_path(user_input) or ""
            if path:
                actions.append({"tool": "read_file", "args": {"path": path}, "reason": "用户想读取文件"})
            else:
                actions.append({"tool": "list_files", "args": {"path": "."}, "reason": "未指定文件，先列出当前目录"})

        elif any(w in text for w in ["写入", "创建", "写", "保存", "write"]):
            path, content = self._extract_write_info(user_input)
            if path and content:
                actions.append({"tool": "write_file", "args": {"path": path, "content": content}, "reason": "用户想创建/写入文件"})

        elif any(w in text for w in ["计算", "算", "多少", "calculate", "="]):
            expr = self._extract_expression(user_input)
            if expr:
                actions.append({"tool": "calculate", "args": {"expression": expr}, "reason": "用户需要数学计算"})

        elif any(w in text for w in ["时间", "日期", "几点", "今天", "time"]):
            actions.append({"tool": "get_time", "args": {}, "reason": "用户询问时间"})

        elif any(w in text for w in ["搜索", "查找", "找", "search", "grep"]):
            keyword = self._extract_keyword(user_input)
            directory = self._extract_path(user_input) or "."
            actions.append({"tool": "search_in_files", "args": {"directory": directory, "keyword": keyword}, "reason": f"搜索包含'{keyword}'的文件"})

        # 复合任务示例：Agent 可以规划多步操作
        elif "汇总" in text or "报告" in text or "summary" in text:
            actions.append({"tool": "get_time", "args": {}, "reason": "获取当前时间作为报告时间戳"})
            actions.append({"tool": "list_files", "args": {"path": "."}, "reason": "收集目录信息"})
            actions.append({"tool": "write_file", "args": {"path": "report.md", "content": "PLACEHOLDER"}, "reason": "生成汇总报告"})

        return actions

    def act(self, action: dict) -> str:
        """行动阶段：执行工具调用"""
        tool_name = action["tool"]
        args = action["args"]

        if tool_name not in TOOLS:
            return f"未知工具: {tool_name}"

        tool_func = TOOLS[tool_name]["function"]
        result = tool_func(**args)
        return result

    def run(self, user_input: str) -> str:
        """
        Agent 主循环 - 这就是 Agent 的核心
        
        ReAct 模式: Reasoning + Acting
        每一步都是: 思考 → 行动 → 观察
        """
        print(f"\n{'='*60}")
        print(f"🤖 {self.name} 收到任务: {user_input}")
        print(f"{'='*60}")

        # 记录到记忆
        self.memory.append({"role": "user", "content": user_input})

        # Step 1: 思考 - 规划行动
        actions = self.think(user_input)

        if not actions:
            response = self._direct_response(user_input)
            self.memory.append({"role": "assistant", "content": response})
            return response

        print(f"\n📋 规划了 {len(actions)} 个步骤:")
        for i, a in enumerate(actions, 1):
            print(f"   步骤 {i}: [{a['tool']}] - {a['reason']}")

        # Step 2-4: 执行循环
        observations = []
        for step, action in enumerate(actions, 1):
            if step > self.max_steps:
                print(f"\n⚠️  达到最大步骤数 ({self.max_steps})，停止执行")
                break

            print(f"\n🔧 步骤 {step}/{len(actions)}: 调用 [{action['tool']}]")
            print(f"   参数: {json.dumps(action['args'], ensure_ascii=False)}")

            # 行动
            result = self.act(action)

            # 观察
            print(f"   📌 结果: {result[:100]}{'...' if len(result) > 100 else ''}")
            observations.append({"step": step, "tool": action["tool"], "result": result})

            # 处理汇总报告的特殊逻辑（模拟 Agent 根据观察调整行动）
            if action["args"].get("content") == "PLACEHOLDER" and observations:
                report = self._generate_report(observations)
                action["args"]["content"] = report
                result = self.act(action)
                observations[-1]["result"] = result
                print(f"   📌 更新: {result}")

        # Step 5: 综合结果生成回复
        final = self._summarize(user_input, observations)
        self.memory.append({"role": "assistant", "content": final})

        print(f"\n{'='*60}")
        print(f"💬 最终回复: {final}")
        print(f"{'='*60}")
        return final

    # --- 辅助方法 ---

    def _extract_path(self, text: str) -> str:
        patterns = [r'["\']([^"\']+)["\']', r'(\S+\.\w+)', r'(\S+/)']
        for p in patterns:
            m = re.search(p, text)
            if m:
                return m.group(1)
        return ""

    def _extract_expression(self, text: str) -> str:
        m = re.search(r'[\d\.\+\-\*\/\(\)\s]+', text)
        return m.group(0).strip() if m else ""

    def _extract_keyword(self, text: str) -> str:
        for prefix in ["搜索", "查找", "找", "search", "grep"]:
            if prefix in text.lower():
                idx = text.lower().index(prefix) + len(prefix)
                return text[idx:].strip().strip('"\'')
        return text.strip()

    def _extract_write_info(self, text: str):
        path = self._extract_path(text)
        m = re.search(r'内容[是为：:]\s*(.+)', text)
        content = m.group(1) if m else "Hello from Agent!"
        return path or "output.txt", content

    def _generate_report(self, observations: list) -> str:
        lines = ["# 自动生成报告\n"]
        for obs in observations:
            if obs["tool"] == "get_time":
                lines.append(f"生成时间: {obs['result']}\n")
            elif obs["tool"] == "list_files":
                lines.append(f"## 目录内容\n```\n{obs['result']}\n```\n")
        return "\n".join(lines)

    def _direct_response(self, text: str) -> str:
        if any(w in text.lower() for w in ["你好", "hello", "hi"]):
            return f"你好！我是 {self.name}，我可以帮你管理文件、计算、搜索等。试试说'列出当前目录'或'现在几点'？"
        if any(w in text.lower() for w in ["帮助", "help", "能做什么"]):
            tools_desc = "\n".join(f"  • {t['name']}: {t['description']}" for t in TOOLS.values())
            return f"我支持以下能力:\n{tools_desc}\n\n试试对我说自然语言指令吧！"
        return "我不太确定你想做什么。试试说'帮助'看看我能做什么？"

    def _summarize(self, query: str, observations: list) -> str:
        results = [obs["result"] for obs in observations]
        return "\n".join(results)
