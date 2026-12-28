# contracts.py
# 역할: LLM 출력을 꺼내고 형식을 검사한다. 형식이 깨졌으면 내용을 믿지 않고 멈춘다.
import json
import re

ALLOWED_SCORES = (1, 3, 5)
CRITIQUE_CHECKS = {
    "missing_boundary": "빠진 경계값",
    "missing_failure": "누락된 실패 케이스",
    "vague_then": "모호한 Then",
    "mock_abuse": "Mock 남용",
}
OTHER = "other"
MIN_WEAKNESSES = 3
MAX_WEAKNESSES = 5
REQUIRED_WEAKNESS_KEYS = ("category", "lines", "problem", "why", "suggestion", "needs_user_input")


class ContractError(RuntimeError):
    pass


def parse_draft(text: str) -> dict:
    return {
        "java": code_block(text, "java"),
        "gherkin": code_block(text, "gherkin"),
        "questions": parse_questions(text),
    }


def code_block(text: str, language: str) -> str:
    blocks = re.findall(rf"^```{language}\s*\n(.*?)^```", text, re.DOTALL | re.MULTILINE)
    if len(blocks) != 1:
        raise ContractError(f"{language} 코드 블록이 {len(blocks)}개 (정확히 1개여야 함)")
    return blocks[0].strip() + "\n"


def parse_questions(text: str) -> list[str]:
    _, _, tail = text.partition("## 질문")
    items = [line[2:].strip() for line in tail.splitlines() if line.startswith("- ")]
    return [q for q in items if q.rstrip(".") != "없음"]


def parse_json(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1:
        raise ContractError(f"응답에 JSON이 없음: {text[:200]}")
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError as e:
        raise ContractError(f"JSON 형식 오류: {e}") from e


def check_critique(critique: dict) -> None:
    checks, weaknesses = critique.get("checks"), critique.get("weaknesses")
    if not isinstance(checks, dict) or set(checks) != set(CRITIQUE_CHECKS):
        raise ContractError("checks의 항목이 점검 항목과 다름")
    if not isinstance(weaknesses, list):
        raise ContractError("weaknesses가 배열이 아님")
    if not MIN_WEAKNESSES <= len(weaknesses) <= MAX_WEAKNESSES:
        raise ContractError(f"약점이 {len(weaknesses)}개 ({MIN_WEAKNESSES}~{MAX_WEAKNESSES}개여야 함)")
    for i, w in enumerate(weaknesses, start=1):
        missing = [k for k in REQUIRED_WEAKNESS_KEYS if k not in w]
        if missing:
            raise ContractError(f"약점 {i}번에 {missing} 없음")
        if not isinstance(w["needs_user_input"], bool):
            raise ContractError(f"약점 {i}번 needs_user_input이 true/false가 아님")

    categories = [w["category"] for w in weaknesses]
    unknown = set(categories) - set(CRITIQUE_CHECKS) - {OTHER}
    if unknown:
        raise ContractError(f"모르는 약점 분류: {sorted(unknown)}")
    for key, check in checks.items():
        if not isinstance(check, dict) or not isinstance(check.get("found"), bool) or not str(check.get("reason", "")).strip():
            raise ContractError(f"'{key}' 점검에 found(true/false)나 reason이 없음")
        # 있다고 해 놓고 약점을 안 쓰거나 그 반대면, 점검 결과를 믿을 수 없다
        if check["found"] != (key in categories):
            raise ContractError(f"'{key}'의 found와 약점 목록이 서로 다름")


def check_evaluation(evaluation: dict, rubric: dict) -> None:
    if not isinstance(evaluation.get("invented_rules"), list):
        raise ContractError("invented_rules가 배열이 아님")
    scores = evaluation.get("rubric_scores")
    if not isinstance(scores, dict) or set(scores) != set(rubric["axes"]):
        raise ContractError("rubric_scores의 축이 루브릭과 다름")
    for key, entry in scores.items():
        if not isinstance(entry, dict) or entry.get("score") not in ALLOWED_SCORES:
            raise ContractError(f"'{key}' 점수가 {ALLOWED_SCORES} 중 하나가 아님")
        if not str(entry.get("reason", "")).strip():
            raise ContractError(f"'{key}' 점수 근거가 없음")
