# pipeline.py
# 역할: 흐름만 통제한다. 생성 → (비평, 평가, 검증) → 판정. REJECT면 한 번만 고쳐서 다시 돈다.
# 사용법: .venv/bin/python pipeline.py briefs/<파일>.json
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

import steps
from contracts import check_critique, check_evaluation, parse_draft, parse_json
from llm import ask_claude
from report import write_report
from rubric import load_rubric, weighted_total
from validate import validate

MAX_REVISIONS = 1
ROOT = Path(__file__).parent


def run(brief_path: Path) -> bool:
    rubric = load_rubric()
    brief = json.loads(brief_path.read_text())
    target = ROOT / "targets" / brief["slug"]
    run_dir = ROOT / "runs" / f"{datetime.now():%Y-%m-%d-%H%M%S}-{brief['slug']}"
    run_dir.mkdir(parents=True)
    write_json(run_dir / "brief.json", brief)

    reviews = [review(brief, rubric, target, steps.gen_input(brief), 1, run_dir)]
    while reviews[-1]["verdict"]["verdict"] == "REJECT" and len(reviews) <= MAX_REVISIONS:
        reviews.append(review(brief, rubric, target, steps.revise_input(brief, reviews[-1]), len(reviews) + 1, run_dir))

    best = max(reviews, key=rank)
    write_json(run_dir / "result.json", {
        "status": best["verdict"]["verdict"],
        "final_version": best["version"],
        "history": [{"version": r["version"], **r["verdict"]} for r in reviews],
    })
    write_report(run_dir, brief, rubric, reviews, best)
    print(f"\n최종: {best['verdict']['verdict']} (v{best['version']}) → {run_dir / 'run-log.md'}")
    return best["verdict"]["verdict"] == "PASS"


def review(brief: dict, rubric: dict, target: Path, gen_prompt: tuple[str, str], version: int, run_dir: Path) -> dict:
    out = run_dir / f"v{version}"
    out.mkdir()
    sessions = {}

    print(f"[v{version}] 1. {'생성' if version == 1 else '수정'} 중...")
    draft = parse_draft(call("1_gen", gen_prompt, out, sessions))
    (out / f"{brief['test_class']}.java").write_text(draft["java"])
    (out / f"{brief['slug']}.feature").write_text(draft["gherkin"])

    print(f"[v{version}] 2. 비평, 3. 평가, 4. 실행 검증 중...")
    # 세 단계는 서로의 결과를 모르고 초안만 본다. 그래서 동시에 돌려도 결과가 같다.
    with ThreadPoolExecutor() as pool:
        critique_job = pool.submit(call, "2_critique", steps.critique_input(brief, draft), out, sessions)
        eval_job = pool.submit(call, "3_eval", steps.eval_input(brief, draft, rubric), out, sessions)
        validate_job = pool.submit(validate, brief, draft, target)
        critique = parse_json(critique_job.result())
        evaluation = parse_json(eval_job.result())
        validation = validate_job.result()
    check_critique(critique)
    check_evaluation(evaluation, rubric)
    write_json(out / "4_validate.json", validation)

    verdict = judge(rubric, evaluation, validation)
    write_json(out / "verdict.json", verdict)
    print(f"[v{version}] {verdict['verdict']} - 가중 평균 {verdict['weighted_total']} {verdict['reasons']}")
    return {"version": version, "draft": draft, "critique": critique, "evaluation": evaluation,
            "validation": validation, "verdict": verdict, "sessions": sessions}


def call(name: str, prompt: tuple[str, str], out: Path, sessions: dict) -> str:
    system, user = prompt
    # 제출할 실행 기록이라, 실제로 보낸 프롬프트와 받은 답을 그대로 남긴다. 답이 깨져도 볼 수 있게 파싱 전에 저장한다.
    (out / f"{name}_input.md").write_text(f"# system\n\n{system}\n\n# user\n\n{user}\n")
    response = ask_claude(system, user)
    (out / f"{name}_output.md").write_text(response["text"] + "\n")
    sessions[name] = {"session_id": response["session_id"], "models": response["models"]}
    return response["text"]


def judge(rubric: dict, evaluation: dict, validation: dict) -> dict:
    # 통과 여부는 LLM이 아니라 코드가 정한다.
    total = weighted_total(rubric, evaluation["rubric_scores"])
    reasons = [f"요구사항에 없는 규칙: {r}" for r in evaluation["invented_rules"]]
    if total < rubric["min_total"]:
        reasons.append(f"가중 평균 {total} < 기준 {rubric['min_total']}")
    reasons += validation["errors"]
    return {"verdict": "REJECT" if reasons else "PASS", "weighted_total": total, "reasons": reasons}


def rank(r: dict) -> tuple[bool, int, float]:
    # 실행 검증은 매번 같은 결과라, 흔들리는 LLM 점수보다 먼저 본다.
    return r["verdict"]["verdict"] == "PASS", -len(r["validation"]["errors"]), r["verdict"]["weighted_total"]


def write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("사용법: .venv/bin/python pipeline.py briefs/<파일>.json")
    sys.exit(0 if run(Path(sys.argv[1])) else 1)
