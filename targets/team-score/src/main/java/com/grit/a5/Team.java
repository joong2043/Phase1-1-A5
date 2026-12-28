package com.grit.a5;

public class Team {

	private static final int MIN_POINTS = 1;
	private static final int MAX_POINTS = 3;

	private int score;

	public void addScore(int points) {
		validatePoints(points);
		score += points;
	}

	public int getScore() {
		return score;
	}

	private void validatePoints(int points) {
		if (points < MIN_POINTS || points > MAX_POINTS) {
			throw new IllegalArgumentException("득점은 1~3점만 가능합니다.");
		}
	}
}
