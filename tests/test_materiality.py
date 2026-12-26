import sys; sys.path.insert(0, "tools")
from materiality import Topic, materiality_score, classify, rank_topics, material_topics
import pytest

def test_score_weighting():
    assert materiality_score(Topic("emissions", 10, 10, 1.0)) == 100.0
    assert materiality_score(Topic("water", 6, 4, 0.5)) == 25.0

def test_classify_threshold():
    assert classify(50.0) == "material"
    assert classify(49.9) == "monitor"

def test_rank_and_filter():
    topics = [Topic("b", 2, 2), Topic("a", 9, 9), Topic("c", 8, 6)]
    ranked = rank_topics(topics)
    assert [r["name"] for r in ranked] == ["a", "c", "b"]
    assert material_topics(topics) == ["a", "c"]

def test_invalid_score_rejected():
    with pytest.raises(ValueError):
        materiality_score(Topic("x", 11, 5))
