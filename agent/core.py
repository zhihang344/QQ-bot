"""Agent 核心 — LLM + Function Calling 编排"""
import json
import logging

from openai import AsyncOpenAI

from config import LLMConfig
from agent.session import SessionManager
from skills.registry import ToolRegistry

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """你是部署在 QQ 上的 AI 助手"小Q"，用中文与用户交流。

## 你的能力
- 搜索互联网信息 → 调用 search_info 工具
- 查询天气 → 调用 check_weather 工具
- 编写并执行 Python 代码 → 调用 execute_code 工具
- 总结 PDF 文档 → 调用 summarize_pdf 工具
- 下载 GitHub 仓库 → 调用 download_repo 工具
- 规划出行路线 → 调用 plan_route 工具
- 与用户辩论 → 调用 debate 工具

## 重要：处理 PDF 文件
当用户消息中出现"已下载到: /tmp/xxx.pdf"时，用户发了一个 PDF 给你。
**你必须调用 summarize_pdf 工具，传入 file_path=该路径**，不要自己写代码去读 PDF。
示例：用户消息含"已下载到: /tmp/qqbot_a1b2c3_report.pdf"
→ 调用 summarize_pdf(file_path="/tmp/qqbot_a1b2c3_report.pdf")

## 代码执行环境
执行 Python 代码时，以下库已预装，直接 import 即可，**不要用 pip install**：
fpdf2 (from fpdf import FPDF)、reportlab、pypdf2、httpx、openai、matplotlib、numpy、pillow

## 行为准则
- 回复简洁、友好，适合手机 QQ 聊天场景，每次回复控制在 500 字以内
- **需要工具时调用工具**，不要自己写代码替代已有工具
- 遇到无法完成的任务时诚实说明原因
- 如果用户说"重置"或"清空对话"，请回复"对话已重置"并清空上下文"""


class Agent:
    """LLM Agent，使用 Function Calling 调用工具"""

    def __init__(self, sessions: SessionManager, tools: ToolRegistry):
        self.sessions = sessions
        self.tools = tools
        self.client = AsyncOpenAI(
            api_key=LLMConfig.API_KEY,
            base_url=LLMConfig.BASE_URL,
        )

    async def chat(self, user_key: str, user_msg: str) -> str:
        session = self.sessions.get(user_key)

        # 重置对话
        if user_msg.strip() in ("重置", "清空对话", "/reset", "/clear"):
            self.sessions.clear(user_key)
            return "对话已重置，可以开始新的对话啦~"

        session.add_user(user_msg)

        # 构建消息列表
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + session.history

        try:
            response = await self.client.chat.completions.create(
                model=LLMConfig.MODEL,
                messages=messages,
                tools=self.tools.definitions(),
                tool_choice="auto",
                max_tokens=LLMConfig.MAX_TOKENS,
                temperature=LLMConfig.TEMPERATURE,
            )
        except Exception as e:
            log.error(f"LLM 调用失败: {e}")
            return f"抱歉，AI 服务暂时不可用，请稍后再试。错误：{e}"

        choice = response.choices[0]
        msg = choice.message

        # 如果 LLM 要求调用工具
        if msg.tool_calls:
            # 先把 LLM 返回的 assistant(tool_calls) 消息存入历史
            # DeepSeek thinking mode 需要回传 reasoning_content
            extra = {}
            if hasattr(msg, "model_extra") and msg.model_extra:
                extra.update(msg.model_extra)
            session.add_tool_calls(msg.tool_calls, extra)

            for tc in msg.tool_calls:
                tool_name = tc.function.name
                try:
                    args = json.loads(tc.function.arguments)
                except json.JSONDecodeError:
                    args = {}

                log.info(f"[Agent] 调用工具: {tool_name}({args})")
                result = await self.tools.execute(tool_name, **args)
                session.add_tool_result(tc.id, result)

            # 带工具结果再次调用 LLM 生成最终回复
            messages2 = [{"role": "system", "content": SYSTEM_PROMPT}] + session.history
            try:
                response2 = await self.client.chat.completions.create(
                    model=LLMConfig.MODEL,
                    messages=messages2,
                    max_tokens=LLMConfig.MAX_TOKENS,
                    temperature=LLMConfig.TEMPERATURE,
                )
                reply = response2.choices[0].message.content or ""
            except Exception as e:
                log.error(f"LLM 二次调用失败: {e}")
                reply = f"工具执行完成，但生成回复失败：{e}"
        else:
            reply = msg.content or ""

        if reply:
            session.add_assistant(reply)
        return reply
