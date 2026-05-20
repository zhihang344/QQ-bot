"""PDF 文件摘要 — 提取 PDF 文本并返回给 LLM 总结"""
import httpx
import tempfile
import os


def summarize_pdf(file_url: str = "", file_path: str = "") -> str:
    """解析 PDF 文件并提取文本内容，返回给 LLM 进行总结。"""
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "*/*",
        "Accept-Encoding": "gzip, deflate, br",
    }

    if file_url:
        try:
            with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
                resp = httpx.get(file_url, headers=headers, follow_redirects=True, timeout=60)
                resp.raise_for_status()
                f.write(resp.content)
                tmp_path = f.name
        except Exception as e:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            return (
                f"下载 PDF 文件失败: {e}\n"
                f"URL: {file_url[:100]}...\n"
                f"提示：QQ 文件链接有时效性，请重新发送文件。"
            )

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
        return "PDF 文件中没有找到可读文本（可能是扫描图片版 PDF，暂不支持 OCR 识别）"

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
