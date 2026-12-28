# llm.py
# 역할: claude -p 호출만 담당한다. 프롬프트 내용이나 흐름은 모른다.
import json
import subprocess
import tempfile

CLAUDE_TIMEOUT_SECONDS = 600


class LlmError(RuntimeError):
    pass


def ask_claude(system_prompt: str, user_prompt: str) -> dict:
    # 매 호출이 새 세션이다. safe-mode와 빈 작업 폴더를 쓰는 이유:
    # CLAUDE.md, 메모리, 옆 폴더의 정답 구현이 세션에 섞이면 분리한 의미가 없다.
    cmd = [
        "claude", "-p",
        "--system-prompt", system_prompt,
        "--output-format", "json",
        "--tools", "",
        "--safe-mode",
        "--strict-mcp-config",
        "--no-session-persistence",
    ]
    with tempfile.TemporaryDirectory() as empty_dir:
        proc = subprocess.run(
            cmd, input=user_prompt, capture_output=True, text=True,
            timeout=CLAUDE_TIMEOUT_SECONDS, cwd=empty_dir,
        )
    if proc.returncode != 0:
        raise LlmError(f"claude 실행 실패 (code={proc.returncode}): {proc.stderr.strip() or proc.stdout[:500]}")

    response = json.loads(proc.stdout)
    if response.get("is_error"):
        raise LlmError(f"claude 응답 오류: {response.get('result')}")
    return {
        "text": response["result"],
        "session_id": response.get("session_id"),
        "models": sorted(response.get("modelUsage", {})),
    }
