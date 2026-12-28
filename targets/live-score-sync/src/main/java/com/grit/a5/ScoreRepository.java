package com.grit.a5;

public interface ScoreRepository {

	Score findByGameId(long gameId);

	void save(long gameId, Score score);
}
