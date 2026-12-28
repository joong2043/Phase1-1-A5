# rubric.py
# 역할: rubric.yaml을 읽고, 평가자 프롬프트용 텍스트와 가중 평균을 만든다.
import math
from pathlib import Path

import yaml

RUBRIC_PATH = Path(__file__).parent / "rubric.yaml"


def load_rubric(path: Path = RUBRIC_PATH) -> dict:
    rubric = yaml.safe_load(path.read_text())
    if not math.isclose(sum(a["weight"] for a in rubric["axes"].values()), 1.0):
        raise ValueError("rubric.yaml의 weight 합이 1.00이 아님")
    return rubric


def to_prompt(rubric: dict) -> str:
    lines = []
    for key, axis in rubric["axes"].items():
        lines.append(f"### {key} ({axis['name']})")
        lines += [f"- {score}점: {text}" for score, text in sorted(axis["scale"].items(), reverse=True)]
        lines.append("")
    return "\n".join(lines)


def weighted_total(rubric: dict, scores: dict) -> float:
    # 산수는 코드가 해야 매번 같은 값이 나온다.
    return round(sum(axis["weight"] * scores[key]["score"] for key, axis in rubric["axes"].items()), 2)
