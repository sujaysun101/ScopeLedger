"""Materiality topic scorer for ESG disclosures."""
from dataclasses import dataclass

@dataclass
class Topic:
    name: str
    stakeholder_score: float
    financial_impact: float
    likelihood: float = 1.0

def materiality_score(topic):
    if not 0 <= topic.stakeholder_score <= 10:
        raise ValueError("stakeholder_score must be 0-10")
    if not 0 <= topic.financial_impact <= 10:
        raise ValueError("financial_impact must be 0-10")
    if not 0 <= topic.likelihood <= 1:
        raise ValueError("likelihood must be 0-1")
    base = 0.5 * topic.stakeholder_score + 0.5 * topic.financial_impact
    return round(base * topic.likelihood * 10, 2)

def classify(score, threshold=50.0):
    return "material" if score >= threshold else "monitor"

def rank_topics(topics, threshold=50.0):
    scored = [{"name": t.name, "score": materiality_score(t),
               "classification": classify(materiality_score(t), threshold)} for t in topics]
    return sorted(scored, key=lambda r: (-r["score"], r["name"]))

def material_topics(topics, threshold=50.0):
    return [r["name"] for r in rank_topics(topics, threshold) if r["classification"] == "material"]
