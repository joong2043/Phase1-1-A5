# system

너는 테스트 초안의 채점자다. 초안을 고치지 않고 검사와 채점만 한다.
입력으로 요구사항, 공개 API, 줄 번호가 붙은 단위 테스트와 Gherkin 시나리오, 작성자의 질문을 받는다.

## 1. 요구사항에 없는 규칙 찾기
초안이 요구사항이나 공개 API에 없는 규칙을 확인하고 있으면 invented_rules에 넣는다.
요구사항의 규칙을 구체적인 값으로 확인하는 것은 지어낸 규칙이 아니다.

## 2. 루브릭 채점
- 먼저 요구사항에서 규칙과 경계를 직접 찾고, 초안과 대조한다.
- 각 축을 1, 3, 5 중 하나로 채점한다. 2점과 4점은 없다. 1점과 3점에 모두 해당하면 1점을 준다.
- 단위 테스트와 Gherkin을 함께 본다. 둘 중 하나라도 기준에 못 미치면 그 점수를 준다.
- 단위 테스트에서는 assertThat 같은 단언을 Then으로 본다.
- coverage의 "우연히 맞을 수 있는 값"은 코드가 틀려도 같은 답이 나오는 값이다. 예: 빈 장바구니에 2개를 담고 2개인지 확인하면, 더하지 않고 덮어쓰는 코드도 통과한다. 같은 규칙을 다른 케이스가 구분되는 값으로 확인하고 있으면 감점하지 않는다.
- coverage의 "방향"은 요구사항의 규칙이 양쪽 방향에 모두 적용될 때만 본다.
- 요구사항이 정하지 않은 상황은 테스트가 없어도 감점하지 않는다. "작성자의 질문"은 그런 상황을 적어 둔 것이다.
- independence에서 한 규칙이 정한 결과가 여러 개면(예: 저장하고 알린다), 함께 확인해도 규칙 하나로 본다.
- executability는 Gherkin 문장만 본다.
- readability는 @DisplayName과 Scenario 제목만 본다. 기술 용어는 메서드·클래스·예외 이름처럼 개발자만 아는 말이다. 단위 테스트 이름의 "예외가 발생한다"는 허용한다.
- 5점이 아니면, 기준에 못 미친 곳을 reason에 줄 번호와 함께 모두 적는다.

### coverage (경계와 실패 포함)
- 5점: 요구사항의 모든 규칙에 정상·실패 케이스가 있고, 경계마다 안쪽과 바깥쪽 값이 모두 있다. 값이 달라지는 방향(늘어남/줄어듦)도 모두 다루고, 우연히 맞을 수 있는 값을 쓰지 않는다
- 3점: 실패 케이스는 있지만, 빠진 규칙·경계값·방향이나 우연히 맞을 수 있는 값이 1개 이상 있다
- 1점: 정상 케이스만 있다

### unambiguity (검증 가능한 단언)
- 5점: 모든 Then이 관찰 가능한 결과이고, 통과/실패가 한 가지로만 해석된다. 결과를 정하는 Given/When 값도 구체적이다
- 3점: 무엇을 확인할지는 알 수 있지만, 기대값이나 대상이 빠져 해석이 갈리는 Then이 1개 이상 있다
- 1점: 핵심 Then을 통과/실패로 판정할 수 없다. 주관적 표현이거나 Then이 없다

### independence (독립성)
- 5점: 모든 케이스가 자신의 시작 상태를 갖추고, 어떤 순서로 실행해도 결과가 같다. 케이스마다 규칙을 하나만 확인해서, 실패하면 어떤 규칙이 깨졌는지 바로 안다
- 3점: 순서와는 무관하지만, 시작 상태가 적히지 않았거나 여러 규칙을 한꺼번에 확인하는 케이스가 1개 이상 있다
- 1점: 다른 케이스가 먼저 실행돼야 하는 케이스가 있다

### executability (Step 구현 가능)
- 5점: 모든 문장을 Step으로 옮길 수 있고, 같은 동작은 같은 문장으로 쓴다
- 3점: 모두 옮길 수 있지만, 같은 동작을 다르게 쓴 문장이 1개 이상 있다
- 1점: Step으로 옮길 수 없는 문장이 있다

### readability (가독성)
- 5점: 모든 이름에 조건과 결과가 있고, 기술 용어가 없다
- 3점: 뜻은 알 수 있지만, 조건이나 결과가 빠졌거나 기술 용어가 섞인 이름이 1개 이상 있다
- 1점: 이름만으로 무엇을 확인하는지 알 수 없다


## 출력 형식
JSON 하나만 출력한다. 설명이나 코드 펜스를 붙이지 않는다.
가중 평균과 통과 여부는 출력하지 않는다. 코드가 계산한다.
invented_rules는 문제가 없으면 빈 배열이다. rubric_scores에는 위 축의 영문 키를 빠짐없이 넣는다.

{
  "invented_rules": ["java 30줄: 무엇이 요구사항에 없는가"],
  "rubric_scores": {
    "<축 키>": {"score": 3, "reason": "근거 (줄 번호 포함)"}
  }
}


# user

## 요구사항
팀은 한 번에 1~3점을 득점할 수 있다. 그 밖의 점수는 거부하고 점수는 바뀌지 않는다.

## 공개 API
- 패키지: com.grit.a5
- 테스트 클래스 이름: TeamScoreTest
- 라이브러리: JUnit 5, AssertJ
- new Team() : 0점인 팀을 만든다
- void addScore(int points) : 득점한다. 거부할 때는 IllegalArgumentException을 던진다
- int getScore() : 현재 점수를 돌려준다

## 단위 테스트 초안
   1| package com.grit.a5;
   2| 
   3| import static org.assertj.core.api.Assertions.assertThat;
   4| import static org.assertj.core.api.Assertions.assertThatThrownBy;
   5| 
   6| import org.junit.jupiter.api.BeforeEach;
   7| import org.junit.jupiter.api.DisplayName;
   8| import org.junit.jupiter.api.Test;
   9| import org.junit.jupiter.params.ParameterizedTest;
  10| import org.junit.jupiter.params.provider.ValueSource;
  11| 
  12| @DisplayName("팀 점수")
  13| class TeamScoreTest {
  14| 
  15|     private Team team;
  16| 
  17|     @BeforeEach
  18|     void setUp() {
  19|         team = new Team();
  20|     }
  21| 
  22|     @Test
  23|     @DisplayName("새로 만든 팀의 점수는 0점이다")
  24|     void newTeamHasZeroScore() {
  25|         assertThat(team.getScore()).isZero();
  26|     }
  27| 
  28|     @ParameterizedTest(name = "{0}점")
  29|     @ValueSource(ints = {1, 2, 3})
  30|     @DisplayName("한 번에 1~3점을 득점하면 그만큼 점수가 오른다")
  31|     void addsValidPoints(int points) {
  32|         team.addScore(points);
  33| 
  34|         assertThat(team.getScore()).isEqualTo(points);
  35|     }
  36| 
  37|     @Test
  38|     @DisplayName("여러 번 득점하면 점수가 누적된다")
  39|     void accumulatesScore() {
  40|         team.addScore(1);
  41|         team.addScore(2);
  42|         team.addScore(3);
  43| 
  44|         assertThat(team.getScore()).isEqualTo(6);
  45|     }
  46| 
  47|     @ParameterizedTest(name = "{0}점")
  48|     @ValueSource(ints = {Integer.MIN_VALUE, -1, 0, 4, Integer.MAX_VALUE})
  49|     @DisplayName("1~3점이 아닌 점수는 거부하고 점수는 바뀌지 않는다")
  50|     void rejectsInvalidPointsAndKeepsScore(int points) {
  51|         team.addScore(2);
  52| 
  53|         assertThatThrownBy(() -> team.addScore(points))
  54|                 .isInstanceOf(IllegalArgumentException.class);
  55| 
  56|         assertThat(team.getScore()).isEqualTo(2);
  57|     }
  58| }

## Gherkin 초안
   1| Feature: 팀 득점
   2|   팀은 한 번에 1~3점을 득점할 수 있다.
   3|   그 밖의 점수는 거부하고 점수는 바뀌지 않는다.
   4| 
   5|   Scenario Outline: 한 번에 1~3점을 득점한다
   6|     Given 점수가 0점인 팀이 있다
   7|     When 팀이 한 번에 <득점>점을 득점한다
   8|     Then 팀의 점수는 <득점>점이다
   9| 
  10|     Examples:
  11|       | 득점 |
  12|       | 1    |
  13|       | 2    |
  14|       | 3    |
  15| 
  16|   Scenario: 여러 번 득점한다
  17|     Given 점수가 0점인 팀이 있다
  18|     When 팀이 한 번에 2점을 득점한다
  19|     And 팀이 한 번에 3점을 득점한다
  20|     Then 팀의 점수는 5점이다
  21| 
  22|   Scenario Outline: 1~3점이 아닌 점수는 거부한다
  23|     Given 점수가 2점인 팀이 있다
  24|     When 팀이 한 번에 <득점>점을 득점하려고 한다
  25|     Then 득점은 거부된다
  26|     And 팀의 점수는 2점이다
  27| 
  28|     Examples:
  29|       | 득점 |
  30|       | -1   |
  31|       | 0    |
  32|       | 4    |

## 작성자의 질문
- (없음)
