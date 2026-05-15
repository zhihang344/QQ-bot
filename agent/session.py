"""会话管理：每个用户的对话历史独立存储"""
import time
from dataclasses import dataclass, field


@dataclass
class Session:
    user_key: str
    history: list[dict] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    last_active: float = field(default_factory=time.time)

    MAX_HISTORY = 20  # 保留最近 20 轮对话

    def add_user(self, content: str):
        self.history.append({"role": "user", "content": content})
        self.last_active = time.time()

    def add_assistant(self, content: str):
        self.history.append({"role": "assistant", "content": content})
        self._trim()

    def add_tool_calls(self, tool_calls_raw: list[dict], extra_fields: dict = None):
        """保存 LLM 返回的 assistant(tool_calls) 消息，保留 reasoning_content 等额外字段"""
        entry = {
            "role": "assistant",
            "content": None,
            "tool_calls": tool_calls_raw,
        }
        if extra_fields:
            entry.update(extra_fields)
        self.history.append(entry)

    def add_tool_result(self, tool_call_id: str, result: str):
        """保存单个工具执行结果"""
        self.history.append({
            "role": "tool",
            "tool_call_id": tool_call_id,
            "content": result,
        })

    def _trim(self):
        """只保留最近消息，避免上下文溢出"""
        if len(self.history) > self.MAX_HISTORY * 2:
            self.history = self.history[-(self.MAX_HISTORY * 2):]


class SessionManager:
    """管理所有用户的会话"""

    def __init__(self, ttl: int = 3600):
        self._sessions: dict[str, Session] = {}
        self._ttl = ttl

    def get(self, user_key: str) -> Session:
        self._gc()
        if user_key not in self._sessions:
            self._sessions[user_key] = Session(user_key=user_key)
        return self._sessions[user_key]

    def clear(self, user_key: str):
        self._sessions.pop(user_key, None)

    def _gc(self):
        """清理过期会话"""
        now = time.time()
        expired = [
            k for k, v in self._sessions.items()
            if now - v.last_active > self._ttl
        ]
        for k in expired:
            del self._sessions[k]
