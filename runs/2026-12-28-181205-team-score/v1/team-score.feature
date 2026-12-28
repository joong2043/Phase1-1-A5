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
