"""PDF 文件摘要 — 提取 PDF 文本并用 LLM 总结"""


def summarize_pdf(file_url: str = "", file_path: str = "") -> str:
    """
    解析 PDF 文件并提取文本内容，返回给 LLM 进行总结。
    QQ Bot 收到文件时会获得下载链接，Agent 应传入 file_url 参数。
    """
    if file_url:
        import httpx
        import tempfile
        import os

        try:
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
                resp = httpx.get(file_url, timeout=30)
                f.write(resp.content)
                tmp_path = f.name
        except Exception as e:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            return f"下载 PDF 文件失败: {e}"
        try:
            text = _extract_text(tmp_path)
            os.unlink(tmp_path)
        except Exception as e:
            os.unlink(tmp_path)
            return f"解析 PDF 失败: {e}"
    elif file_path:
        try:
            text = _extract_text(file_path)
        except Exception as e:
            return f"解析 PDF 失败: {e}"
    else:
        return "请提供一个 PDF 文件（在 QQ 中发送文件给机器人即可），或提供文件路径"

    if not text.strip():
        return "PDF 文件中没有找到可读文本（可能是扫描图片版 PDF，暂不支持）"

    return f"PDF 文本内容（共 {len(text)} 字）：\n\n{text[:3000]}"


def _extract_text(path: str) -> str:
    from pypdf import PdfReader
    reader = PdfReader(path)
    parts = []
    for page in reader.pages:
        t = page.extract_text()
        if t:
            parts.append(t)
    return "\n".join(parts)
