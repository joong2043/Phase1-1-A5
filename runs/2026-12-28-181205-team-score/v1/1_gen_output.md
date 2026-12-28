```java
package com.grit.a5;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

@DisplayName("팀 점수")
class TeamScoreTest {

    private Team team;

    @BeforeEach
    void setUp() {
        team = new Team();
    }

    @Test
    @DisplayName("새로 만든 팀의 점수는 0점이다")
    void newTeamHasZeroScore() {
        assertThat(team.getScore()).isZero();
    }

    @ParameterizedTest(name = "{0}점")
    @ValueSource(ints = {1, 2, 3})
    @DisplayName("한 번에 1~3점을 득점하면 그만큼 점수가 오른다")
    void addsValidPoints(int points) {
        team.addScore(points);

        assertThat(team.getScore()).isEqualTo(points);
    }

    @Test
    @DisplayName("여러 번 득점하면 점수가 누적된다")
    void accumulatesScore() {
        team.addScore(1);
        team.addScore(2);
        team.addScore(3);

        assertThat(team.getScore()).isEqualTo(6);
    }

    @ParameterizedTest(name = "{0}점")
    @ValueSource(ints = {Integer.MIN_VALUE, -1, 0, 4, Integer.MAX_VALUE})
    @DisplayName("1~3점이 아닌 점수는 거부하고 점수는 바뀌지 않는다")
    void rejectsInvalidPointsAndKeepsScore(int points) {
        team.addScore(2);

        assertThatThrownBy(() -> team.addScore(points))
                .isInstanceOf(IllegalArgumentException.class);

        assertThat(team.getScore()).isEqualTo(2);
    }
}
```

```gherkin
Feature: 팀 득점
  팀은 한 번에 1~3점을 득점할 수 있다.
  그 밖의 점수는 거부하고 점수는 바뀌지 않는다.

  Scenario Outline: 한 번에 1~3점을 득점한다
    Given 점수가 0점인 팀이 있다
    When 팀이 한 번에 <득점>점을 득점한다
    Then 팀의 점수는 <득점>점이다

    Examples:
      | 득점 |
      | 1    |
      | 2    |
      | 3    |

  Scenario: 여러 번 득점한다
    Given 점수가 0점인 팀이 있다
    When 팀이 한 번에 2점을 득점한다
    And 팀이 한 번에 3점을 득점한다
    Then 팀의 점수는 5점이다

  Scenario Outline: 1~3점이 아닌 점수는 거부한다
    Given 점수가 2점인 팀이 있다
    When 팀이 한 번에 <득점>점을 득점하려고 한다
    Then 득점은 거부된다
    And 팀의 점수는 2점이다

    Examples:
      | 득점 |
      | -1   |
      | 0    |
      | 4    |
```

## 질문
- 없음
