"""工具注册中心 — 管理所有可用工具，生成 OpenAI Function Calling 定义"""
import inspect
import json
import logging
from typing import Any, Callable

log = logging.getLogger(__name__)


class Tool:
    def __init__(self, name: str, description: str, parameters: dict, func: Callable):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.func = func

    def to_openai(self) -> dict:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": self.parameters,
                    "required": [],
                },
            },
        }

    async def execute(self, **kwargs) -> str:
        try:
            # 过滤多余参数，只传函数实际接受的
            valid_params = set(inspect.signature(self.func).parameters.keys())
            filtered = {k: v for k, v in kwargs.items() if k in valid_params}
            result = self.func(**filtered)
            if hasattr(result, "__await__"):
                result = await result
            if isinstance(result, str):
                return result[:2000]
            return json.dumps(result, ensure_ascii=False, indent=2)[:2000]
        except Exception as e:
            log.error(f"工具 [{self.name}] 执行失败: {e}")
            return f"执行失败: {e}"


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool):
        self._tools[tool.name] = tool

    def definitions(self) -> list[dict]:
        return [t.to_openai() for t in self._tools.values()]

    async def execute(self, name: str, **kwargs) -> str:
        tool = self._tools.get(name)
        if not tool:
            return f"未找到工具: {name}"
        return await tool.execute(**kwargs)
