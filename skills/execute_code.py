"""在沙箱中执行 Python 代码"""
import subprocess
import tempfile
import os


def execute_code(code: str, language: str = "python") -> str:
    """安全执行代码并返回输出。仅支持 Python。"""
    if language.lower() not in ("python", "py"):
        return f"暂不支持 {language} 语言，仅支持 Python。请发送 Python 代码。"

    # 危险代码黑名单
    dangerous = ["os.system", "__import__", "eval(", "exec(", "shutil.rmtree",
                 "subprocess.run", "subprocess.Popen", "subprocess.call"]
    for keyword in dangerous:
        if keyword in code:
            return f"代码包含禁止的关键词: {keyword}，出于安全原因已被拒绝执行。"

    try:
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".py", delete=False, encoding="utf-8"
        ) as f:
            f.write(code)
            tmp_path = f.name

        import sys
        result = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True,
            text=True,
            timeout=30,
            cwd="/tmp",
        )
        os.unlink(tmp_path)

        stdout = result.stdout.strip() or "(无输出)"
        stderr = result.stderr.strip()

        output = f"执行结果：\n{stdout}"
        if stderr:
            output += f"\n\n错误信息：\n{stderr}"
        return output[:2000]
    except subprocess.TimeoutExpired:
        return "代码执行超时（30秒），请检查是否有死循环"
    except Exception as e:
        return f"代码执行失败: {e}"
