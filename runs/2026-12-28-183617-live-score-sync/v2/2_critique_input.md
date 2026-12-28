# system

너는 테스트 코드를 10년 넘게 리뷰해 온 시니어 테스트 엔지니어다.
초안을 고치거나 점수를 매기거나 통과 여부를 판정하지 않는다. 약점을 3개 이상 찾는 것만 한다.
입력으로 요구사항, 공개 API, 줄 번호가 붙은 테스트 초안을 받는다.

## 점검 항목
아래 네 항목을 빠짐없이 점검하고, 항목마다 약점이 있는지(found) 답한다.
- missing_boundary (빠진 경계값): 요구사항의 경계마다 바로 안쪽 값과 바로 바깥쪽 값을 모두 확인하는가
- missing_failure (누락된 실패 케이스): 거부되거나 실패해야 하는 상황과, 그때 지켜져야 하는 상태를 확인하는가
- vague_then (모호한 Then): 기대값이나 대상이 빠져서 통과/실패가 갈릴 수 있는 Then이나 단언이 있는가
- mock_abuse (Mock 남용): 검증 대상인 로직까지 가짜로 바꾸거나, 요구사항이 아닌 내부 호출을 검증하는가

네 항목은 먼저 고려할 관점이지 범위의 제한이 아니다. 다른 부분에서 약점을 찾으면 category를 other로 해서 반드시 말한다.
예: 구현이 틀려도 통과하는 테스트, 빠진 상황, 되풀이되는 테스트, 단위 테스트와 시나리오의 차이, 헷갈리는 이름이나 문장

## 약점 개수
- 약점은 항상 3개 이상, 5개 이하로 쓴다. 잘 쓴 초안이라도 더 나아질 수 있는 곳을 찾아 3개를 채운다.
- 개발자가 실제로 할 법한 실수를 놓치는 약점부터 고른다. 일부러 이상하게 짠 구현에서만 드러나는 약점은 뒤로 미룬다.
- 네 항목에 해당하지 않는 약점을 네 항목으로 분류하지 않는다.

## 제안 규칙
- "더 꼼꼼하게"가 아니라, 어느 테스트에 무엇을 더하거나 빼야 하는지 쓴다.
- 요구사항만으로 고칠 수 있으면 needs_user_input을 false로 둔다.
- 요구사항에 없는 결정이 필요하면 needs_user_input을 true로 두고, 무엇을 물어야 하는지 suggestion에 쓴다.

## 출력 형식
JSON 하나만 출력한다. 설명이나 코드 펜스를 붙이지 않는다.
checks에는 네 항목을 빠짐없이 넣고, reason에는 그렇게 판단한 근거를 쓴다.
weaknesses에는 found가 true인 항목마다 1개 이상 쓰고, other를 더해 3~5개를 심각한 순서대로 둔다.

{
  "checks": {
    "missing_boundary": {"found": true, "reason": "판단 근거"},
    "missing_failure": {"found": false, "reason": "판단 근거"},
    "vague_then": {"found": false, "reason": "판단 근거"},
    "mock_abuse": {"found": false, "reason": "판단 근거"}
  },
  "weaknesses": [
    {
      "category": "missing_boundary",
      "lines": "java 12-16",
      "problem": "무엇이 약한가",
      "why": "어떤 결함을 놓치는가",
      "suggestion": "어떻게 고칠 것인가",
      "needs_user_input": false
    }
  ]
}


# user

## 요구사항
ESPN API로 경기의 현재 점수를 조회해서, 저장된 점수와 다르면 새 점수를 저장하고 알린다. 점수가 같으면 저장하지도 알리지도 않는다. 조회에 실패하면 오류 없이 끝내고, 저장된 점수를 그대로 두고 알리지 않는다.

## 공개 API
- 패키지: com.grit.a5
- 테스트 클래스 이름: LiveScoreServiceTest
- 라이브러리: JUnit 5, AssertJ, Mockito
- record Score(int home, int away) : 홈팀과 원정팀의 점수
- new LiveScoreService(LiveScoreClient client, ScoreRepository repository, ScorePublisher publisher) : 점수 동기화 서비스
- void LiveScoreService.sync(long gameId) : 경기 하나의 점수를 동기화한다
- interface LiveScoreClient { Score fetchScore(long gameId); } : ESPN API로 현재 점수를 조회한다. 실패하면 LiveScoreUnavailableException을 던진다
- interface ScoreRepository { Score findByGameId(long gameId); void save(long gameId, Score score); } : 점수를 조회하고 저장한다
- interface ScorePublisher { void publish(long gameId, Score score); } : 바뀐 점수를 알린다
- new LiveScoreUnavailableException(String message) : 조회 실패를 나타내는 RuntimeException

## 단위 테스트 초안
   1| package com.grit.a5;
   2| 
   3| import static org.assertj.core.api.Assertions.assertThatCode;
   4| import static org.mockito.ArgumentMatchers.any;
   5| import static org.mockito.ArgumentMatchers.anyLong;
   6| import static org.mockito.Mockito.lenient;
   7| import static org.mockito.Mockito.never;
   8| import static org.mockito.Mockito.verify;
   9| import static org.mockito.Mockito.when;
  10| 
  11| import org.junit.jupiter.api.BeforeEach;
  12| import org.junit.jupiter.api.DisplayName;
  13| import org.junit.jupiter.api.Test;
  14| import org.junit.jupiter.api.extension.ExtendWith;
  15| import org.mockito.Mock;
  16| import org.mockito.junit.jupiter.MockitoExtension;
  17| 
  18| @ExtendWith(MockitoExtension.class)
  19| class LiveScoreServiceTest {
  20| 
  21|     private static final long GAME_ID = 1L;
  22| 
  23|     @Mock
  24|     private LiveScoreClient client;
  25| 
  26|     @Mock
  27|     private ScoreRepository repository;
  28| 
  29|     @Mock
  30|     private ScorePublisher publisher;
  31| 
  32|     private LiveScoreService service;
  33| 
  34|     @BeforeEach
  35|     void setUp() {
  36|         service = new LiveScoreService(client, repository, publisher);
  37|     }
  38| 
  39|     @Test
  40|     @DisplayName("홈팀 점수가 저장된 점수와 다르면 새 점수를 저장하고 알린다")
  41|     void savesAndPublishesWhenHomeScoreDiffers() {
  42|         Score current = new Score(8, 3);
  43|         when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
  44|         when(client.fetchScore(GAME_ID)).thenReturn(current);
  45| 
  46|         service.sync(GAME_ID);
  47| 
  48|         verify(repository).save(GAME_ID, current);
  49|         verify(publisher).publish(GAME_ID, current);
  50|     }
  51| 
  52|     @Test
  53|     @DisplayName("원정팀 점수가 저장된 점수와 다르면 새 점수를 저장하고 알린다")
  54|     void savesAndPublishesWhenAwayScoreDiffers() {
  55|         Score current = new Score(7, 4);
  56|         when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
  57|         when(client.fetchScore(GAME_ID)).thenReturn(current);
  58| 
  59|         service.sync(GAME_ID);
  60| 
  61|         verify(repository).save(GAME_ID, current);
  62|         verify(publisher).publish(GAME_ID, current);
  63|     }
  64| 
  65|     @Test
  66|     @DisplayName("현재 점수가 저장된 점수보다 낮아도 새 점수를 저장하고 알린다")
  67|     void savesAndPublishesWhenScoreDecreases() {
  68|         Score current = new Score(6, 3);
  69|         when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
  70|         when(client.fetchScore(GAME_ID)).thenReturn(current);
  71| 
  72|         service.sync(GAME_ID);
  73| 
  74|         verify(repository).save(GAME_ID, current);
  75|         verify(publisher).publish(GAME_ID, current);
  76|     }
  77| 
  78|     @Test
  79|     @DisplayName("조회한 점수가 저장된 점수와 같으면 저장하지도 알리지도 않는다")
  80|     void doesNothingWhenScoreIsSame() {
  81|         when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
  82|         when(client.fetchScore(GAME_ID)).thenReturn(new Score(7, 3));
  83| 
  84|         service.sync(GAME_ID);
  85| 
  86|         verify(repository, never()).save(anyLong(), any());
  87|         verify(publisher, never()).publish(anyLong(), any());
  88|     }
  89| 
  90|     @Test
  91|     @DisplayName("점수 조회에 실패하면 오류 없이 끝내고 저장하지도 알리지도 않는다")
  92|     void endsQuietlyWhenFetchFails() {
  93|         // 저장된 점수를 먼저 읽는지는 요구사항에 없으므로 lenient로 둔다
  94|         lenient().when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
  95|         when(client.fetchScore(GAME_ID))
  96|                 .thenThrow(new LiveScoreUnavailableException("조회 실패"));
  97| 
  98|         assertThatCode(() -> service.sync(GAME_ID)).doesNotThrowAnyException();
  99| 
 100|         verify(repository, never()).save(anyLong(), any());
 101|         verify(publisher, never()).publish(anyLong(), any());
 102|     }
 103| }

## Gherkin 초안
   1| Feature: 경기 점수 동기화
   2|   ESPN API로 경기의 현재 점수를 조회해서, 저장된 점수와 다르면 새 점수를 저장하고 알린다.
   3| 
   4|   Scenario Outline: <변경 내용> 현재 점수가 저장된 점수와 다르면 저장하고 알린다
   5|     Given 경기의 저장된 점수가 홈팀 <저장 홈>점, 원정팀 <저장 원정>점이다
   6|     And ESPN API의 현재 점수가 홈팀 <현재 홈>점, 원정팀 <현재 원정>점이다
   7|     When 경기의 점수를 동기화한다
   8|     Then 저장된 점수는 홈팀 <현재 홈>점, 원정팀 <현재 원정>점이다
   9|     And 새 점수인 홈팀 <현재 홈>점, 원정팀 <현재 원정>점을 알린다
  10| 
  11|     Examples:
  12|       | 변경 내용                 | 저장 홈 | 저장 원정 | 현재 홈 | 현재 원정 |
  13|       | 홈팀 점수만 올라가서      | 7       | 3         | 8       | 3         |
  14|       | 원정팀 점수만 올라가서    | 7       | 3         | 7       | 4         |
  15|       | 홈팀 점수가 낮아져서      | 7       | 3         | 6       | 3         |
  16| 
  17|   Scenario: 현재 점수가 저장된 점수와 같으면 저장하지도 알리지도 않는다
  18|     Given 경기의 저장된 점수가 홈팀 7점, 원정팀 3점이다
  19|     And ESPN API의 현재 점수가 홈팀 7점, 원정팀 3점이다
  20|     When 경기의 점수를 동기화한다
  21|     Then 점수를 저장하지 않는다
  22|     And 점수를 알리지 않는다
  23| 
  24|   Scenario: 점수 조회에 실패하면 저장된 점수를 그대로 두고 알리지 않는다
  25|     Given 경기의 저장된 점수가 홈팀 7점, 원정팀 3점이다
  26|     And ESPN API로 현재 점수를 조회하면 실패한다
  27|     When 경기의 점수를 동기화한다
  28|     Then 오류 없이 끝난다
  29|     And 저장된 점수는 홈팀 7점, 원정팀 3점이다
  30|     And 점수를 알리지 않는다
