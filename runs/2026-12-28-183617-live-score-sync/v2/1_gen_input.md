# system

너는 테스트 초안을 고치는 테스트 설계자다.
요구사항, 직전 초안, 지적 사항을 받아 다음 초안을 만든다.

## 고치는 원칙
- 처음부터 다시 쓰지 않는다. 지적받은 부분만 고치고 나머지는 그대로 둔다.
- 고치는 순서: (1) 요구사항에 없는 규칙 → (2) 실행 검증 실패 → (3) 점수가 낮은 축 → (4) 비평가의 약점
- 요구사항에 없는 규칙을 만들지 않는다. 지적을 반영하려면 새 규칙이 필요할 때는 반영하지 말고 "## 질문"에 적는다.
- 입력에 적힌 라이브러리와 공개 API만 쓴다.

## 출력 형식
아래 두 코드 블록과 질문 목록만 출력한다. 줄 번호와 변경 설명은 넣지 않는다.

```java
(단위 테스트 파일 전체)
```

```gherkin
(feature 파일 전체)
```

## 질문
- 없음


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
  42|         Score current = new Score(3, 0);
  43|         when(repository.findByGameId(GAME_ID)).thenReturn(new Score(0, 0));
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
  55|         Score current = new Score(0, 7);
  56|         when(repository.findByGameId(GAME_ID)).thenReturn(new Score(0, 0));
  57|         when(client.fetchScore(GAME_ID)).thenReturn(current);
  58| 
  59|         service.sync(GAME_ID);
  60| 
  61|         verify(repository).save(GAME_ID, current);
  62|         verify(publisher).publish(GAME_ID, current);
  63|     }
  64| 
  65|     @Test
  66|     @DisplayName("조회한 점수가 저장된 점수와 같으면 저장하지도 알리지도 않는다")
  67|     void doesNothingWhenScoreIsSame() {
  68|         when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
  69|         when(client.fetchScore(GAME_ID)).thenReturn(new Score(7, 3));
  70| 
  71|         service.sync(GAME_ID);
  72| 
  73|         verify(repository, never()).save(anyLong(), any());
  74|         verify(publisher, never()).publish(anyLong(), any());
  75|     }
  76| 
  77|     @Test
  78|     @DisplayName("점수 조회에 실패하면 오류 없이 끝내고 저장하지도 알리지도 않는다")
  79|     void endsQuietlyWhenFetchFails() {
  80|         // 저장된 점수를 먼저 읽는지는 요구사항에 없으므로 lenient로 둔다
  81|         lenient().when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
  82|         when(client.fetchScore(GAME_ID))
  83|                 .thenThrow(new LiveScoreUnavailableException("조회 실패"));
  84| 
  85|         assertThatCode(() -> service.sync(GAME_ID)).doesNotThrowAnyException();
  86| 
  87|         verify(repository, never()).save(anyLong(), any());
  88|         verify(publisher, never()).publish(anyLong(), any());
  89|     }
  90| }

## Gherkin 초안
   1| Feature: 경기 점수 동기화
   2|   ESPN API로 경기의 현재 점수를 조회해서, 저장된 점수와 다르면 새 점수를 저장하고 알린다.
   3| 
   4|   Scenario: 현재 점수가 저장된 점수와 다르면 저장하고 알린다
   5|     Given 경기의 저장된 점수가 홈팀 0점, 원정팀 0점이다
   6|     And ESPN API의 현재 점수가 홈팀 3점, 원정팀 0점이다
   7|     When 경기의 점수를 동기화한다
   8|     Then 저장된 점수는 홈팀 3점, 원정팀 0점이다
   9|     And 새 점수인 홈팀 3점, 원정팀 0점을 알린다
  10| 
  11|   Scenario: 현재 점수가 저장된 점수와 같으면 저장하지도 알리지도 않는다
  12|     Given 경기의 저장된 점수가 홈팀 7점, 원정팀 3점이다
  13|     And ESPN API의 현재 점수가 홈팀 7점, 원정팀 3점이다
  14|     When 경기의 점수를 동기화한다
  15|     Then 점수를 저장하지 않는다
  16|     And 점수를 알리지 않는다
  17| 
  18|   Scenario: 점수 조회에 실패하면 저장된 점수를 그대로 두고 알리지 않는다
  19|     Given 경기의 저장된 점수가 홈팀 7점, 원정팀 3점이다
  20|     And ESPN API로 현재 점수를 조회하면 실패한다
  21|     When 경기의 점수를 동기화한다
  22|     Then 오류 없이 끝난다
  23|     And 저장된 점수는 홈팀 7점, 원정팀 3점 그대로이다
  24|     And 점수를 알리지 않는다

## 요구사항에 없는 규칙
- (없음)

## 실행 검증 실패
- 결함을 잡지 못함: 점수가 커질 때만 저장하고 알림

## 루브릭 점수와 근거
- coverage 3점: 다름·같음·조회 실패 규칙은 모두 다루고, 홈팀과 원정팀 점수가 다른 경우도 나눠 확인한다. 그러나 '다르면 저장하고 알린다'는 점수가 줄어드는 경우에도 적용되는데, 점수가 다른 케이스는 모두 늘어나는 방향뿐이다(java 42~43줄 0→3, java 55~56줄 0→7, gherkin 5~6줄 0→3). 점수가 정정되어 줄어드는 케이스가 없어, 새 점수가 더 클 때만 저장하는 잘못된 코드도 통과한다. 또한 이 케이스들은 저장된 점수가 모두 0:0이라, 새 점수로 바꾸지 않고 기존 점수에 더하는 코드도 같은 값이 나와 통과한다(java 43줄, 56줄, gherkin 5줄).
- unambiguity 5점: 모든 Then이 저장된 점수, 알린 점수, 저장·알림이 없음, 오류 없음처럼 관찰 가능한 결과이고 통과/실패가 한 가지로 해석된다. 결과를 정하는 Given의 점수도 구체적이다.
- independence 5점: 단위 테스트는 케이스마다 새 mock과 서비스로 시작하고 필요한 상태를 직접 설정하며, Gherkin도 시나리오마다 Given에 시작 상태를 적었다. 저장과 알림을 함께 확인하는 것은 한 규칙의 결과이므로 케이스마다 규칙을 하나만 확인한다.
- executability 3점: 모든 문장을 Step으로 옮길 수 있다. 그러나 저장된 점수의 값을 확인하는 같은 동작을 gherkin 8줄은 '저장된 점수는 홈팀 3점, 원정팀 0점이다', 23줄은 '저장된 점수는 홈팀 7점, 원정팀 3점 그대로이다'로 다르게 써서 Step이 둘로 나뉜다.
- readability 5점: 모든 @DisplayName과 Scenario 제목에 조건(점수가 다르면, 같으면, 조회에 실패하면)과 결과(저장·알림 여부)가 있고, 메서드·클래스·예외 이름 같은 기술 용어가 없다.

## 비평가의 약점
- java 42-43, 55-56, gherkin 5-6: 점수가 다른 경우의 예시가 모두 0:0에서 점수가 늘어나는 경우뿐이다. 현재 점수가 저장된 점수보다 낮은 경우가 없다. → 단위 테스트에 저장된 점수 7:3, 현재 점수 6:3일 때 6:3을 저장하고 알리는 테스트를 추가한다. 기존 홈팀, 원정팀 테스트의 값도 7:3에서 8:3, 7:3에서 7:4처럼 1점 차이로 바꾸면 경계 바로 바깥쪽을 양방향으로 확인할 수 있다.
- gherkin 4-9, java 52-63: 단위 테스트는 홈팀만 다른 경우와 원정팀만 다른 경우를 나누어 확인하지만, Gherkin에는 홈팀 점수가 바뀌는 예시만 있다. → gherkin 4-9를 Scenario Outline으로 바꾸고 Examples에 홈팀만 바뀐 경우(0:0에서 3:0), 원정팀만 바뀐 경우(0:0에서 0:7), 점수가 낮아진 경우(7:3에서 6:3)를 넣는다.
