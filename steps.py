# steps.py
# 역할: LLM 세션 네 개(생성, 비평, 평가, 수정)의 입력을 만든다. 각 세션은 여기서 넘긴 것만 안다.
from pathlib import Path

from rubric import to_prompt

PROMPTS = Path(__file__).parent / "prompts"


def gen_input(brief: dict) -> tuple[str, str]:
    return read("gen_system.md"), brief_section(brief)


def critique_input(brief: dict, draft: dict) -> tuple[str, str]:
    return read("critic_system.md"), brief_section(brief) + draft_section(draft)


def eval_input(brief: dict, draft: dict, rubric: dict) -> tuple[str, str]:
    # 비평 결과를 넘기지 않는 이유: 채점이 비평을 따라가지 않게 하려고.
    system = read("eval_system.md").replace("{rubric}", to_prompt(rubric))
    questions = "\n\n## 작성자의 질문\n" + bullet(draft["questions"])
    return system, brief_section(brief) + draft_section(draft) + questions


def revise_input(brief: dict, review: dict) -> tuple[str, str]:
    scores = review["evaluation"]["rubric_scores"]
    # 사용자 결정이 필요한 약점을 넘기면 규칙을 지어내서 채운다.
    weaknesses = [w for w in review["critique"]["weaknesses"] if not w["needs_user_input"]]
    user = (
        brief_section(brief) + draft_section(review["draft"])
        + "\n\n## 요구사항에 없는 규칙\n" + bullet(review["evaluation"]["invented_rules"])
        + "\n\n## 실행 검증 실패\n" + bullet(review["validation"]["errors"])
        + "\n\n## 루브릭 점수와 근거\n" + bullet([f"{k} {s['score']}점: {s['reason']}" for k, s in scores.items()])
        + "\n\n## 비평가의 약점\n" + bullet([f"{w['lines']}: {w['problem']} → {w['suggestion']}" for w in weaknesses])
    )
    return read("revise_system.md"), user


def brief_section(brief: dict) -> str:
    return (
        f"## 요구사항\n{brief['requirement']}\n\n"
        f"## 공개 API\n- 패키지: {brief['package']}\n- 테스트 클래스 이름: {brief['test_class']}\n"
        f"- 라이브러리: {', '.join(brief['libraries'])}\n"
        + bullet(brief["api"])
    )


def draft_section(draft: dict) -> str:
    return (
        "\n\n## 단위 테스트 초안\n" + number_lines(draft["java"])
        + "\n\n## Gherkin 초안\n" + number_lines(draft["gherkin"])
    )


def number_lines(text: str) -> str:
    return "\n".join(f"{i:4d}| {line}" for i, line in enumerate(text.splitlines(), start=1))


def bullet(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items) if items else "- (없음)"


def read(name: str) -> str:
    return (PROMPTS / name).read_text()
