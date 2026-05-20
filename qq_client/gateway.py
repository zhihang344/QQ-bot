"""QQ Bot Gateway — WebSocket 连接 + 消息收发"""
import logging

from botpy import Client as QQClient
from botpy.flags import Intents
from botpy.message import C2CMessage, GroupMessage

from agent.core import Agent
from agent.session import SessionManager

log = logging.getLogger(__name__)


class QQBotGateway(QQClient):
    """QQ Bot 网关：继承 botpy.Client，当收到 QQ 消息时转交 Agent 处理"""

    def __init__(self, app_id: str, app_secret: str):
        intents = Intents(
            direct_message=True,          # C2C 私聊
            public_guild_messages=True,   # 频道公域消息
            guild_messages=True,          # 频道消息
            public_messages=True,         # 群聊消息
        )
        super().__init__(intents=intents)
        self._app_id = app_id
        self._app_secret = app_secret
        self.agent: Agent = None
        self.sessions: SessionManager = None

    def set_agent(self, agent: Agent, sessions: SessionManager):
        self.agent = agent
        self.sessions = sessions

    def run(self):
        """启动机器人（阻塞）"""
        log.info("[QQBot] 正在启动，连接 QQ WebSocket...")
        super().run(self._app_id, self._app_secret)

    # ── C2C 私聊 ──────────────────────────────

    async def on_c2c_message_create(self, message: C2CMessage):
        user_id = message.author.user_openid
        content = message.content.strip()

        # 检测附件（图片、PDF等）→ 用 bot 认证 session 下载到本地
        attachments = getattr(message, "attachments", None) or []
        for att in attachments:
            url = getattr(att, "url", "")
            filename = getattr(att, "filename", "未知文件")
            if url:
                local_path = await self._download_attachment(url, filename)
                if local_path:
                    content += f"\n[用户发送了文件: {filename}，已下载到: {local_path}]"
                else:
                    content += f"\n[用户发送了文件: {filename}，下载链接: {url}]"

        log.info(f"[C2C] {user_id}: {content}")

        reply = await self.agent.chat(str(user_id), content)
        await self._send_c2c(message, reply)

    # ── 群聊 @ ──────────────────────────────

    async def on_group_at_message_create(self, message: GroupMessage):
        user_id = message.author.member_openid
        group_id = message.group_openid
        content = message.content.strip()

        log.info(f"[GROUP] group={group_id} user={user_id}: {content}")

        reply = await self.agent.chat(f"group:{group_id}:{user_id}", content)
        await self._send_group(message, reply)

    # ── 消息发送 ─────────────────────────────

    async def _send_c2c(self, message: C2CMessage, reply: str):
        """发送 C2C 私聊回复，支持长文本自动分段"""
        for chunk in self._split_long_text(reply):
            await self.api.post_c2c_message(
                openid=message.author.user_openid,
                msg_type=0,
                content=chunk,
                msg_id=message.id,
            )

    async def _send_group(self, message: GroupMessage, reply: str):
        """发送群聊回复"""
        for chunk in self._split_long_text(reply):
            await self.api.post_group_message(
                group_openid=message.group_openid,
                msg_type=0,
                content=chunk,
                msg_id=message.id,
            )

    async def _download_attachment(self, url: str, filename: str) -> str | None:
        """下载 QQ 附件到本地临时文件"""
        import tempfile
        import httpx

        try:
            async with httpx.AsyncClient(timeout=60, follow_redirects=True) as client:
                resp = await client.get(url, headers={
                    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                    "Accept": "*/*",
                })
                resp.raise_for_status()

            suffix = f"_{filename}" if filename else ""
            with tempfile.NamedTemporaryFile(
                suffix=suffix, delete=False, prefix="qqbot_"
            ) as f:
                f.write(resp.content)
                return f.name
        except Exception as e:
            log.warning(f"[Gateway] 下载附件失败: {e}")
            return None

    @staticmethod
    def _split_long_text(text: str, max_len: int = 1900) -> list:
        """QQ 消息有长度限制，超长时按段落或换行分段"""
        if len(text) <= max_len:
            return [text]
        chunks = []
        for paragraph in text.split("\n"):
            if len(paragraph) <= max_len:
                chunks.append(paragraph)
            else:
                for i in range(0, len(paragraph), max_len):
                    chunks.append(paragraph[i:i + max_len])
        return chunks
