{
  "checks": {
    "missing_boundary": {"found": false, "reason": "허용 범위 1~3의 바로 안쪽 값(1, 3)과 바로 바깥쪽 값(0, 4)을 단위 테스트(java 29, 48)와 Gherkin(12-14, 30-32)에서 모두 확인한다."},
    "missing_failure": {"found": false, "reason": "범위 밖 점수의 예외 발생과 점수 유지를 함께 확인한다(java 53-56, gherkin 25-26). 시작 점수가 2점이라 거부하면서 점수를 0으로 초기화하는 결함도 잡는다."},
    "vague_then": {"found": false, "reason": "점수 단언은 모두 구체적인 값과 비교하고, 거부는 공개 API에 정해진 IllegalArgumentException으로 확인한다. Gherkin의 '득점은 거부된다'도 바로 뒤에서 점수 2점을 확인하므로 통과와 실패가 갈리지 않는다."},
    "mock_abuse": {"found": false, "reason": "Mock 없이 실제 Team 객체를 만들고 공개 API인 addScore와 getScore의 결과만 확인한다."}
  },
  "weaknesses": [
    {
      "category": "other",
      "lines": "java 28-35, gherkin 5-14",
      "problem": "유효 득점 테스트가 항상 0점에서 시작해서, '그만큼 점수가 오른다'는 이름과 달리 점수가 더해졌는지 덮어써졌는지 구분하지 못한다.",
      "why": "score += points를 score = points로 잘못 써도 이 테스트는 1, 2, 3 모두 통과한다. 이 결함은 누적 테스트(java 37-45, gherkin 16-20)만 잡으므로, 이 테스트의 실패 여부만으로는 이름이 약속한 동작을 믿을 수 없다.",
      "suggestion": "addsValidPoints에서 먼저 team.addScore(2)를 호출하고 기대값을 2 + points로 바꾼다. Gherkin은 Given을 '점수가 2점인 팀이 있다'로 바꾸고 Examples에 '합계' 열(3, 4, 5)을 더해 Then에서 <합계>점을 확인한다.",
      "needs_user_input": false
    },
    {
      "category": "other",
      "lines": "java 47-57, gherkin 22-32",
      "problem": "거부된 직후의 점수만 확인하고, 거부 뒤에 유효한 득점을 이어서 할 수 있는지는 확인하지 않는다.",
      "why": "거부된 뒤 팀이 더 이상 득점하지 못하거나, 거부된 값이 다음 득점에 섞여 들어가는 결함을 놓친다. 단순한 구현에서는 드물어서 심각도는 낮다.",
      "suggestion": "단위 테스트에 '거부된 뒤에도 유효한 득점은 더해진다'를 하나 추가한다. 2점 득점, 4점 거부, 3점 득점 순서로 호출하고 getScore()가 5인지 확인한다.",
      "needs_user_input": false
    },
    {
      "category": "other",
      "lines": "gherkin 5-32, java 28-57",
      "problem": "Gherkin 시나리오가 단위 테스트의 유효 득점, 누적, 거부 확인을 거의 같은 값으로 되풀이해서 두 테스트의 역할이 나뉘지 않는다.",
      "why": "새로 잡는 결함은 거의 없는데 규칙이 바뀌면 두 곳을 함께 고쳐야 한다. 한쪽만 고치면 문서와 테스트가 어긋나고, 경기 중 득점과 거부가 이어지는 흐름은 어느 쪽에서도 드러나지 않는다.",
      "suggestion": "경계값 전체는 단위 테스트에 맡긴다. Gherkin에서는 16-20행의 누적 시나리오를 '2점 득점, 4점 득점 시도 거부, 3점 득점 후 5점' 흐름으로 바꾸고, 두 Scenario Outline의 Examples는 규칙을 설명하는 대표값만 남긴다.",
      "needs_user_input": false
    }
  ]
}
