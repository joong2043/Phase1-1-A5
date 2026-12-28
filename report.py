# report.py
# 역할: 실행 결과를 사람이 읽는 기록(run-log.md)으로 옮긴다. 판단은 하지 않는다.
from pathlib import Path

from contracts import CRITIQUE_CHECKS


def write_report(run_dir: Path, brief: dict, rubric: dict, reviews: list[dict], best: dict) -> None:
    lines = [
        f"# 실행 기록: {brief['slug']}", "",
        f"- 요구사항: {brief['requirement']}",
        f"- 결과: **{best['verdict']['verdict']}** (v{best['version']}, 가중 평균 {best['verdict']['weighted_total']})",
        "- 실제로 보낸 프롬프트와 답: 각 버전 폴더의 `*_input.md`, `*_output.md`", "",
    ]
    for r in reviews:
        lines += version_section(r, rubric)
    (run_dir / "run-log.md").write_text("\n".join(lines))


def version_section(r: dict, rubric: dict) -> list[str]:
    scores, validation = r["evaluation"]["rubric_scores"], r["validation"]
    lines = [f"## v{r['version']}: {r['verdict']['verdict']}", "", "### 세션", "", "| 단계 | 세션 ID | 모델 |", "|---|---|---|"]
    lines += [f"| {name} | `{s['session_id']}` | {', '.join(s['models'])} |" for name, s in sorted(r["sessions"].items())]
    lines += ["", "### 1. 생성", "", f"- 단위 테스트 {validation['test_count']}개 실행, 시나리오 {validation['scenario_count']}개"]
    lines += [f"- 질문: {q}" for q in r["draft"]["questions"]]
    lines += ["", "### 2. 비평", "", "| 점검 항목 | 약점 | 근거 |", "|---|---|---|"]
    for key, name in CRITIQUE_CHECKS.items():
        check = r["critique"]["checks"][key]
        lines.append(f"| {name} | {'있음' if check['found'] else '없음'} | {cell(check['reason'])} |")
    lines.append("")
    for i, w in enumerate(r["critique"]["weaknesses"], start=1):
        mark = " **[사용자 결정 필요]**" if w["needs_user_input"] else ""
        lines.append(f"{i}. [{CRITIQUE_CHECKS.get(w['category'], '그 외')}] ({w['lines']}) {w['problem']} → {w['suggestion']}{mark}")
    lines += ["", "### 3. 평가", "", "| 축 | 가중치 | 점수 | 근거 |", "|---|---|---|---|"]
    lines += [f"| {k} | {a['weight']} | {scores[k]['score']} | {cell(scores[k]['reason'])} |" for k, a in rubric["axes"].items()]
    lines += ["", f"- 가중 평균: **{r['verdict']['weighted_total']}** (기준 {rubric['min_total']})"]
    lines += [f"- 요구사항에 없는 규칙: {len(r['evaluation']['invented_rules'])}개"]
    lines += ["", "### 4. 실행 검증", "", "| 넣은 결함 | 잡았나 | 실패한 테스트 |", "|---|---|---|"]
    lines += [f"| {m['name']} | {'O' if m['caught'] else 'X'} | {cell(', '.join(m['failed_tests']))} |" for m in validation["mutants"]]
    lines += ["", "### 판정", ""]
    lines += [f"- {x}" for x in r["verdict"]["reasons"]] or ["- 모든 기준을 통과"]
    return lines + [""]


def cell(text: str) -> str:
    return text.replace("|", "\\|").replace("\n", " ")
