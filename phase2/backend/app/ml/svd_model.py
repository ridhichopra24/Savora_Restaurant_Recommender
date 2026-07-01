"""
Matrix-factorization SVD recommender, implemented in pure NumPy (SGD).

This replaces scikit-surprise (which has no prebuilt Windows wheels and needs a
C++/Cython toolchain). The math is the standard biased-SVD objective Surprise's
SVD uses:

    r_hat(u,i) = mu + b_u + b_i + p_u . q_i

trained by stochastic gradient descent with L2 regularization.
"""
import json
import os
import pickle

import numpy as np


class SVDRecommender:
    def __init__(self, n_factors=50, lr=0.005, reg=0.02, n_epochs=30, seed=42):
        self.n_factors = n_factors
        self.lr = lr
        self.reg = reg
        self.n_epochs = n_epochs
        self.rng = np.random.default_rng(seed)
        self.user_index = {}   # raw user_id -> matrix row
        self.item_index = {}   # raw restaurant_id -> matrix row
        self.global_mean = 0.0

    def fit(self, samples):
        """samples: iterable of (user_id, item_id, rating)."""
        samples = list(samples)
        users = sorted({s[0] for s in samples})
        items = sorted({s[1] for s in samples})
        self.user_index = {u: idx for idx, u in enumerate(users)}
        self.item_index = {i: idx for idx, i in enumerate(items)}
        n_users, n_items = len(users), len(items)

        self.global_mean = float(np.mean([s[2] for s in samples]))
        self.bu = np.zeros(n_users)
        self.bi = np.zeros(n_items)
        self.P = self.rng.normal(0, 0.1, (n_users, self.n_factors))
        self.Q = self.rng.normal(0, 0.1, (n_items, self.n_factors))

        encoded = [(self.user_index[u], self.item_index[i], r) for u, i, r in samples]
        for _ in range(self.n_epochs):
            self.rng.shuffle(encoded)
            for u, i, r in encoded:
                pred = self.global_mean + self.bu[u] + self.bi[i] + self.P[u] @ self.Q[i]
                err = r - pred
                self.bu[u] += self.lr * (err - self.reg * self.bu[u])
                self.bi[i] += self.lr * (err - self.reg * self.bi[i])
                pu = self.P[u].copy()
                self.P[u] += self.lr * (err * self.Q[i] - self.reg * self.P[u])
                self.Q[i] += self.lr * (err * pu - self.reg * self.Q[i])
        return self

    def predict(self, user_id, item_id) -> float:
        """Predicted rating, clipped to [1, 5]. Handles unseen users/items."""
        est = self.global_mean
        u = self.user_index.get(user_id)
        i = self.item_index.get(item_id)
        if u is not None:
            est += self.bu[u]
        if i is not None:
            est += self.bi[i]
        if u is not None and i is not None:
            est += self.P[u] @ self.Q[i]
        return float(np.clip(est, 1.0, 5.0))

    def known_items(self):
        return list(self.item_index.keys())

    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            pickle.dump(self, f)

    @staticmethod
    def load(path):
        with open(path, "rb") as f:
            return pickle.load(f)
