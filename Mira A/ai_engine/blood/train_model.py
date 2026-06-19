"""
ai_engine/blood/train_model.py
----------------------------------
Synthetic dataset generation + training for the blood-panel risk classifier.
Run directly (`python -m ai_engine.blood.train_model`) or imported and
auto-triggered by predictor.py on first use.
"""
import os
import numpy as np

from ai_engine.trainer import train_and_save, RANDOM_SEED
from ai_engine.blood.rules import evaluate_flags, overall_risk_level

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
FEATURE_ORDER = ["glucose", "hemoglobin", "cholesterol"]


def _generate_dataset(n_samples: int = 4000, noise_rate: float = 0.05):
    rng = np.random.default_rng(RANDOM_SEED)

    component = rng.integers(0, 3, n_samples)
    glucose = np.where(component == 0, rng.normal(85, 7, n_samples),
               np.where(component == 1, rng.normal(112, 8, n_samples),
                                          rng.normal(165, 25, n_samples)))
    glucose = np.clip(glucose, 40, 400)

    component = rng.integers(0, 3, n_samples)
    hemoglobin = np.where(component == 0, rng.normal(10.0, 1.0, n_samples),
                  np.where(component == 1, rng.normal(14.5, 1.0, n_samples),
                                             rng.normal(18.5, 0.8, n_samples)))
    hemoglobin = np.clip(hemoglobin, 4, 22)

    component = rng.integers(0, 3, n_samples)
    cholesterol = np.where(component == 0, rng.normal(170, 15, n_samples),
                   np.where(component == 1, rng.normal(215, 12, n_samples),
                                              rng.normal(270, 30, n_samples)))
    cholesterol = np.clip(cholesterol, 100, 400)

    labels = np.array([
        overall_risk_level(evaluate_flags(g, h, c))
        for g, h, c in zip(glucose, hemoglobin, cholesterol)
    ])

    flip_mask = rng.random(n_samples) < noise_rate
    classes = np.array(["low", "moderate", "high"])
    random_labels = rng.choice(classes, size=n_samples)
    labels = np.where(flip_mask, random_labels, labels)

    X = np.column_stack([glucose, hemoglobin, cholesterol])
    return X, labels


def train_and_save_model(model_path: str = MODEL_PATH):
    return train_and_save(_generate_dataset, model_path, FEATURE_ORDER)


if __name__ == "__main__":
    train_and_save_model()
