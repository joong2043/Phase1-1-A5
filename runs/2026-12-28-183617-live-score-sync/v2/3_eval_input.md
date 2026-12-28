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

## 작성자의 질문
- (없음)
