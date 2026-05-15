"""下载并摘要 GitHub 仓库"""
import subprocess
import tempfile
import os


def download_repo(repo_url: str) -> str:
    """克隆 GitHub 仓库并返回文件结构和 README 摘要"""
    if not repo_url.startswith("https://github.com/"):
        return "请提供有效的 GitHub 仓库链接，例如 https://github.com/user/repo"

    try:
        tmpdir = tempfile.mkdtemp(prefix="repo_")
        result = subprocess.run(
            ["git", "clone", "--depth", "1", repo_url, tmpdir],
            capture_output=True, text=True, timeout=60,
        )
        if result.returncode != 0:
            return f"克隆仓库失败: {result.stderr}"

        # 文件结构（限制深度 3 层）
        structure = _list_files(tmpdir, max_depth=3)

        # 查找 README
        readme_content = ""
        for fname in os.listdir(tmpdir):
            if fname.lower().startswith("readme"):
                with open(os.path.join(tmpdir, fname), "r") as f:
                    readme_content = f.read()[:1000]
                break

        # 清理
        subprocess.run(["rm", "-rf", tmpdir])

        repo_name = repo_url.rstrip("/").split("/")[-1]
        summary = f"仓库「{repo_name}」已下载。\n\n文件结构:\n{structure}"
        if readme_content:
            summary += f"\n\nREADME 摘要:\n{readme_content}"
        return summary[:2000]
    except subprocess.TimeoutExpired:
        return "克隆仓库超时（60秒），仓库可能过大"
    except Exception as e:
        return f"下载仓库失败: {e}"


def _list_files(path: str, prefix: str = "", max_depth: int = 3) -> str:
    """递归列出文件树"""
    if max_depth <= 0:
        return ""
    lines = []
    try:
        entries = sorted(os.listdir(path))
        for i, entry in enumerate(entries):
            if entry.startswith(".") and entry != ".git":
                continue
            full = os.path.join(path, entry)
            is_last = (i == len(entries) - 1)
            connector = "└── " if is_last else "├── "
            if os.path.isdir(full):
                lines.append(f"{prefix}{connector}{entry}/")
                sub_prefix = prefix + ("    " if is_last else "│   ")
                lines.append(_list_files(full, sub_prefix, max_depth - 1))
            else:
                lines.append(f"{prefix}{connector}{entry}")
    except PermissionError:
        pass
    return "\n".join(l for l in lines if l)
