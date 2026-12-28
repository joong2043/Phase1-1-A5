```java
package com.grit.a5;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyLong;
import static org.mockito.Mockito.lenient;
import static org.mockito.Mockito.never;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

@ExtendWith(MockitoExtension.class)
class LiveScoreServiceTest {

    private static final long GAME_ID = 1L;

    @Mock
    private LiveScoreClient client;

    @Mock
    private ScoreRepository repository;

    @Mock
    private ScorePublisher publisher;

    private LiveScoreService service;

    @BeforeEach
    void setUp() {
        service = new LiveScoreService(client, repository, publisher);
    }

    @Test
    @DisplayName("홈팀 점수가 저장된 점수와 다르면 새 점수를 저장하고 알린다")
    void savesAndPublishesWhenHomeScoreDiffers() {
        Score current = new Score(8, 3);
        when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
        when(client.fetchScore(GAME_ID)).thenReturn(current);

        service.sync(GAME_ID);

        verify(repository).save(GAME_ID, current);
        verify(publisher).publish(GAME_ID, current);
    }

    @Test
    @DisplayName("원정팀 점수가 저장된 점수와 다르면 새 점수를 저장하고 알린다")
    void savesAndPublishesWhenAwayScoreDiffers() {
        Score current = new Score(7, 4);
        when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
        when(client.fetchScore(GAME_ID)).thenReturn(current);

        service.sync(GAME_ID);

        verify(repository).save(GAME_ID, current);
        verify(publisher).publish(GAME_ID, current);
    }

    @Test
    @DisplayName("현재 점수가 저장된 점수보다 낮아도 새 점수를 저장하고 알린다")
    void savesAndPublishesWhenScoreDecreases() {
        Score current = new Score(6, 3);
        when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
        when(client.fetchScore(GAME_ID)).thenReturn(current);

        service.sync(GAME_ID);

        verify(repository).save(GAME_ID, current);
        verify(publisher).publish(GAME_ID, current);
    }

    @Test
    @DisplayName("조회한 점수가 저장된 점수와 같으면 저장하지도 알리지도 않는다")
    void doesNothingWhenScoreIsSame() {
        when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
        when(client.fetchScore(GAME_ID)).thenReturn(new Score(7, 3));

        service.sync(GAME_ID);

        verify(repository, never()).save(anyLong(), any());
        verify(publisher, never()).publish(anyLong(), any());
    }

    @Test
    @DisplayName("점수 조회에 실패하면 오류 없이 끝내고 저장하지도 알리지도 않는다")
    void endsQuietlyWhenFetchFails() {
        // 저장된 점수를 먼저 읽는지는 요구사항에 없으므로 lenient로 둔다
        lenient().when(repository.findByGameId(GAME_ID)).thenReturn(new Score(7, 3));
        when(client.fetchScore(GAME_ID))
                .thenThrow(new LiveScoreUnavailableException("조회 실패"));

        assertThatCode(() -> service.sync(GAME_ID)).doesNotThrowAnyException();

        verify(repository, never()).save(anyLong(), any());
        verify(publisher, never()).publish(anyLong(), any());
    }
}
```

```gherkin
Feature: 경기 점수 동기화
  ESPN API로 경기의 현재 점수를 조회해서, 저장된 점수와 다르면 새 점수를 저장하고 알린다.

  Scenario Outline: <변경 내용> 현재 점수가 저장된 점수와 다르면 저장하고 알린다
    Given 경기의 저장된 점수가 홈팀 <저장 홈>점, 원정팀 <저장 원정>점이다
    And ESPN API의 현재 점수가 홈팀 <현재 홈>점, 원정팀 <현재 원정>점이다
    When 경기의 점수를 동기화한다
    Then 저장된 점수는 홈팀 <현재 홈>점, 원정팀 <현재 원정>점이다
    And 새 점수인 홈팀 <현재 홈>점, 원정팀 <현재 원정>점을 알린다

    Examples:
      | 변경 내용                 | 저장 홈 | 저장 원정 | 현재 홈 | 현재 원정 |
      | 홈팀 점수만 올라가서      | 7       | 3         | 8       | 3         |
      | 원정팀 점수만 올라가서    | 7       | 3         | 7       | 4         |
      | 홈팀 점수가 낮아져서      | 7       | 3         | 6       | 3         |

  Scenario: 현재 점수가 저장된 점수와 같으면 저장하지도 알리지도 않는다
    Given 경기의 저장된 점수가 홈팀 7점, 원정팀 3점이다
    And ESPN API의 현재 점수가 홈팀 7점, 원정팀 3점이다
    When 경기의 점수를 동기화한다
    Then 점수를 저장하지 않는다
    And 점수를 알리지 않는다

  Scenario: 점수 조회에 실패하면 저장된 점수를 그대로 두고 알리지 않는다
    Given 경기의 저장된 점수가 홈팀 7점, 원정팀 3점이다
    And ESPN API로 현재 점수를 조회하면 실패한다
    When 경기의 점수를 동기화한다
    Then 오류 없이 끝난다
    And 저장된 점수는 홈팀 7점, 원정팀 3점이다
    And 점수를 알리지 않는다
```

## 질문
- 없음
