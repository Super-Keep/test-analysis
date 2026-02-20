#!/usr/bin/env python3
"""
🤖 Agent Demo - 交互式运行

运行方式: python main.py

这个 Demo 展示 Agent 的核心原理:
  ┌─────────┐
  │  用户输入 │
  └────┬────┘
       ▼
  ┌─────────┐     ┌─────────┐     ┌─────────┐
  │  思考     │────▶│  行动    │────▶│  观察    │
  │ (Think)  │     │ (Act)   │     │(Observe) │
  └─────────┘     └─────────┘     └────┬────┘
       ▲                                │
       └────────────────────────────────┘
                  循环直到完成
"""
from agent import Agent


def main():
    agent = Agent(name="FileAssistant")

    print("🤖 Agent Demo - 理解 Agent 的工作原理")
    print("=" * 50)
    print("试试这些指令:")
    print("  • 你好")
    print("  • 帮助")
    print("  • 列出当前目录")
    print("  • 现在几点")
    print("  • 计算 123 * 456 + 789")
    print("  • 读取 main.py")
    print("  • 创建 hello.txt 内容是: Hello Agent World!")
    print("  • 搜索 agent")
    print("  • 生成汇总报告")
    print("  • quit 退出")
    print("=" * 50)

    while True:
        try:
            user_input = input("\n👤 你: ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("quit", "exit", "q", "退出"):
                print("👋 再见！")
                break

            agent.run(user_input)

        except KeyboardInterrupt:
            print("\n👋 再见！")
            break
        except Exception as e:
            print(f"❌ 错误: {e}")


if __name__ == "__main__":
    main()
