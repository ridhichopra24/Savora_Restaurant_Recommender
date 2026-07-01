"""Ranking-quality metrics (Precision@K, Recall@K, NDCG@K) and their tests."""
import numpy as np


def precision_at_k(recommended: list, relevant: set, k: int) -> float:
    if k == 0:
        return 0.0
    topk = recommended[:k]
    hits = sum(1 for r in topk if r in relevant)
    return hits / k


def recall_at_k(recommended: list, relevant: set, k: int) -> float:
    if not relevant:
        return 0.0
    topk = recommended[:k]
    hits = sum(1 for r in topk if r in relevant)
    return hits / len(relevant)


def ndcg_at_k(recommended: list, relevant: set, k: int) -> float:
    topk = recommended[:k]
    dcg = sum(1.0 / np.log2(idx + 2) for idx, r in enumerate(topk) if r in relevant)
    ideal_hits = min(len(relevant), k)
    idcg = sum(1.0 / np.log2(idx + 2) for idx in range(ideal_hits))
    return float(dcg / idcg) if idcg > 0 else 0.0


# ---------- Tests ----------
def test_precision_at_k():
    recommended = [1, 2, 3, 4, 5]
    relevant = {2, 4, 6}
    assert precision_at_k(recommended, relevant, 5) == 2 / 5
    assert precision_at_k(recommended, relevant, 2) == 1 / 2


def test_recall_at_k():
    recommended = [1, 2, 3, 4, 5]
    relevant = {2, 4, 6}
    assert recall_at_k(recommended, relevant, 5) == 2 / 3


def test_ndcg_perfect_ranking_is_one():
    recommended = [1, 2, 3]
    relevant = {1, 2, 3}
    assert abs(ndcg_at_k(recommended, relevant, 3) - 1.0) < 1e-9


def test_ndcg_rewards_higher_placement():
    relevant = {3}
    early = ndcg_at_k([3, 1, 2], relevant, 3)   # relevant item first
    late = ndcg_at_k([1, 2, 3], relevant, 3)    # relevant item last
    assert early > late


def test_empty_relevant_set():
    assert recall_at_k([1, 2, 3], set(), 3) == 0.0
