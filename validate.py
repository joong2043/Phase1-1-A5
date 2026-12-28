# validate.py
# 역할: LLM 없이 실제로 실행해서 검증한다. 같은 초안이면 항상 같은 결과가 나온다.
#   1) Gherkin 문법  2) 정답 구현에서 모두 통과  3) 결함을 넣으면 실패
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml
from gherkin.errors import CompositeParserException, ParserError
from gherkin.parser import Parser

GRADLE_TIMEOUT_SECONDS = 300
# LLM이 쓴 코드를 내 컴퓨터에서 실행하므로, 테스트에 필요한 패키지만 허용한다.
BASE_IMPORTS = ("java.util.",)
LIBRARY_IMPORTS = {"JUnit 5": "org.junit.jupiter.", "AssertJ": "org.assertj.core.api.", "Mockito": "org.mockito."}
# 단어 단위로 찾는다. 그래야 Runtime은 막고 RuntimeException은 허용한다.
BANNED_WORDS = ("System", "Runtime", "ProcessBuilder", "Thread", "java.io", "java.nio", "java.net", "java.lang.reflect", "Class.forName")


def validate(brief: dict, draft: dict, target: Path) -> dict:
    scenario_count, errors = check_gherkin(draft["gherkin"])
    errors += check_java_safety(draft["java"], brief["libraries"])
    result = {"scenario_count": scenario_count, "test_count": 0, "mutants": [], "errors": errors}
    if errors:
        return result

    spec = yaml.safe_load((target / "mutants.yaml").read_text())
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "target"
        shutil.copytree(target, work, ignore=shutil.ignore_patterns("build", ".gradle"))
        test_dir = work / "src/test/java" / brief["package"].replace(".", "/")
        test_dir.mkdir(parents=True)
        (test_dir / f"{brief['test_class']}.java").write_text(draft["java"])

        outcome = run_tests(work)
        result["test_count"] = outcome["tests"]
        if outcome["status"] != "PASS":
            errors.append(f"정답 구현에서 통과하지 못함: {outcome['detail']}")
            return result

        source = work / spec["file"]
        original = source.read_text()
        for mutant in spec["mutants"]:
            if original.count(mutant["find"]) != 1:
                raise RuntimeError(f"결함을 넣을 위치가 정확히 1곳이 아님: {mutant['name']}")
            source.write_text(original.replace(mutant["find"], mutant["replace"]))
            mutated = run_tests(work)
            if mutated["status"] == "BROKEN":
                raise RuntimeError(f"결함을 넣은 코드가 실행되지 않음: {mutant['name']}\n{mutated['detail']}")
            caught = mutated["status"] == "FAIL"
            result["mutants"].append({"name": mutant["name"], "caught": caught, "failed_tests": mutated["failed"]})
            if not caught:
                errors.append(f"결함을 잡지 못함: {mutant['name']}")
    return result


def check_gherkin(text: str) -> tuple[int, list[str]]:
    try:
        feature = Parser().parse(text).get("feature")
    except (CompositeParserException, ParserError) as e:
        return 0, [f"Gherkin 문법 오류: {e}"]
    children = feature["children"] if feature else []
    scenarios = [c["scenario"] for c in children if "scenario" in c]
    if not scenarios:
        return 0, ["Gherkin에 시나리오가 없음"]
    return len(scenarios), []


def check_java_safety(java: str, libraries: list[str]) -> list[str]:
    allowed = BASE_IMPORTS + tuple(LIBRARY_IMPORTS[name] for name in libraries)
    imports = re.findall(r"^\s*import\s+(?:static\s+)?([\w.*]+)\s*;", java, re.MULTILINE)
    errors = [f"허용하지 않은 import: {i}" for i in imports if not i.startswith(allowed)]
    return errors + [f"허용하지 않은 코드: {t}" for t in BANNED_WORDS if re.search(rf"\b{re.escape(t)}\b", java)]


def run_tests(work: Path) -> dict:
    reports = work / "build/test-results/test"
    shutil.rmtree(reports, ignore_errors=True)
    # --rerun: 이전 결과를 재사용하지 않고 테스트를 항상 다시 실행한다
    proc = subprocess.run(["./gradlew", "test", "--rerun", "--console=plain"], cwd=work,
                          capture_output=True, text=True, timeout=GRADLE_TIMEOUT_SECONDS)
    cases = [case for xml in reports.glob("*.xml") for case in ET.parse(xml).getroot().iter("testcase")]
    failed = [c.get("name") for c in cases if c.find("failure") is not None or c.find("error") is not None]
    if not cases:
        # 컴파일 오류처럼 테스트가 아예 실행되지 않은 경우를 "결함을 잡음"으로 세지 않는다
        return {"status": "BROKEN", "tests": 0, "failed": [], "detail": (proc.stderr or proc.stdout)[-1500:]}
    status = "FAIL" if failed else "PASS"
    return {"status": status, "tests": len(cases), "failed": failed, "detail": ", ".join(failed)}
