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
        Score current = new Score(3, 0);
        when(repository.findByGameId(GAME_ID)).thenReturn(new Score(0, 0));
        when(client.fetchScore(GAME_ID)).thenReturn(current);

        service.sync(GAME_ID);

        verify(repository).save(GAME_ID, current);
        verify(publisher).publish(GAME_ID, current);
    }

    @Test
    @DisplayName("원정팀 점수가 저장된 점수와 다르면 새 점수를 저장하고 알린다")
    void savesAndPublishesWhenAwayScoreDiffers() {
        Score current = new Score(0, 7);
        when(repository.findByGameId(GAME_ID)).thenReturn(new Score(0, 0));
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

  Scenario: 현재 점수가 저장된 점수와 다르면 저장하고 알린다
    Given 경기의 저장된 점수가 홈팀 0점, 원정팀 0점이다
    And ESPN API의 현재 점수가 홈팀 3점, 원정팀 0점이다
    When 경기의 점수를 동기화한다
    Then 저장된 점수는 홈팀 3점, 원정팀 0점이다
    And 새 점수인 홈팀 3점, 원정팀 0점을 알린다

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
    And 저장된 점수는 홈팀 7점, 원정팀 3점 그대로이다
    And 점수를 알리지 않는다
```

## 질문
- 저장된 점수가 아직 없는 경기는 어떻게 처리하나요? 이때 `findByGameId`가 무엇을 반환하는지(null, 예외 등)와, 조회한 점수를 저장하고 알려야 하는지가 적혀 있지 않습니다.
- 새 점수를 저장하는 데 실패하면 알림을 보내야 하나요? 저장과 알림의 순서도 정해져 있나요?
- 저장한 뒤 알림에 실패하면 저장된 점수를 그대로 두나요, 아니면 되돌리나요? 오류는 호출한 쪽에 전달하나요?
