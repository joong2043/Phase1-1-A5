package com.grit.a5;

public class LiveScoreService {

	private final LiveScoreClient client;
	private final ScoreRepository repository;
	private final ScorePublisher publisher;

	public LiveScoreService(LiveScoreClient client, ScoreRepository repository, ScorePublisher publisher) {
		this.client = client;
		this.repository = repository;
		this.publisher = publisher;
	}

	public void sync(long gameId) {
		Score saved = repository.findByGameId(gameId);
		Score live;
		try {
			live = client.fetchScore(gameId);
		} catch (LiveScoreUnavailableException e) {
			return;
		}
		if (live.equals(saved)) {
			return;
		}
		repository.save(gameId, live);
		publisher.publish(gameId, live);
	}
}
