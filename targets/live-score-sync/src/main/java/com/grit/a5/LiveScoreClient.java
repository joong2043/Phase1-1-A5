package com.grit.a5;

/** ESPN API로 경기의 현재 점수를 조회한다. */
public interface LiveScoreClient {

	Score fetchScore(long gameId);
}
