import pytest

from wummula.retrieval import VECTORIZER_PARAMS, TOKEN_PATTERN, build_index, save_index, TfidfRetriever


def test_dedup_keeps_highest_upvoted_answer(pairs):
    assert [p.id for p in pairs] == ["0", "1", "2", "3"]
    assert pairs[0].answer.startswith("Try a regular bedtime")


def test_search_finds_relevant_question(retriever):
    hits = retriever.search("I can't sleep at night, insomnia", 3)
    assert hits[0].pair.id == "0" and hits[0].score > 0.3


def test_no_match_returns_empty(retriever):
    assert retriever.search("zebra quantum violin", 3) == []


def test_scores_match_scikit_learn(pairs, retriever):
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity

    vec = TfidfVectorizer(token_pattern=TOKEN_PATTERN, **VECTORIZER_PARAMS)
    m = vec.fit_transform([p.question for p in pairs])
    for q in ["anxious before meetings at work", "losing my mother grief crying", "money arguments partner"]:
        expected = cosine_similarity(vec.transform([q]), m)[0]
        got = {h.pair.id: h.score for h in retriever.search(q, len(pairs))}
        for i, p in enumerate(pairs):
            assert got.get(p.id, 0.0) == pytest.approx(expected[i], abs=1e-5)


def test_index_roundtrip(tmp_path, pairs):
    path = tmp_path / "idx.json"
    save_index(build_index(pairs), path)
    assert TfidfRetriever.load(path).search("grief", 1)[0].pair.id == "2"
