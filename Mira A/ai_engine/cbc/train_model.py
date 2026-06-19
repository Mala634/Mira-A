"""
ai_engine/cbc/train_model.py
---------------------------------
Synthetic dataset generation + training for the CBC panel risk classifier.
"""
import os
import numpy as np

from ai_engine.trainer import train_and_save, RANDOM_SEED
from ai_engine.cbc.rules import evaluate_flags, overall_risk_level

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
FEATURE_ORDER = ["platelets", "rbc", "wbc"]


def _generate_dataset(n_samples: int = 4000, noise_rate: float = 0.05):
    rng = np.random.default_rng(RANDOM_SEED)

    component = rng.integers(0, 3, n_samples)
    platelets = np.where(component == 0, rng.normal(90000, 25000, n_samples),
                 np.where(component == 1, rng.normal(300000, 60000, n_samples),
                                            rng.normal(520000, 60000, n_samples)))
    platelets = np.clip(platelets, 10000, 900000)

    component = rng.integers(0, 3, n_samples)
    rbc = np.where(component == 0, rng.normal(3.5, 0.4, n_samples),
           np.where(component == 1, rng.normal(4.9, 0.4, n_samples),
                                      rng.normal(6.4, 0.4, n_samples)))
    rbc = np.clip(rbc, 1.5, 8.0)

    component = rng.integers(0, 3, n_samples)
    wbc = np.where(component == 0, rng.normal(2800, 600, n_samples),
           np.where(component == 1, rng.normal(7500, 1500, n_samples),
                                      rng.normal(14500, 2500, n_samples)))
    wbc = np.clip(wbc, 500, 30000)

    labels = np.array([
        overall_risk_level(evaluate_flags(p, r, w))
        for p, r, w in zip(platelets, rbc, wbc)
    ])

    flip_mask = rng.random(n_samples) < noise_rate
    classes = np.array(["low", "moderate", "high"])
    random_labels = rng.choice(classes, size=n_samples)
    labels = np.where(flip_mask, random_labels, labels)

    X = np.column_stack([platelets, rbc, wbc])
    return X, labels


def train_and_save_model(model_path: str = MODEL_PATH):
    return train_and_save(_generate_dataset, model_path, FEATURE_ORDER)


if __name__ == "__main__":
    train_and_save_model()
