"""
ai_engine/symptom/train_model.py
-------------------------------------
Synthetic dataset generation + training for the fever/cold/flu symptom
classifier. Features: temperature (°F) plus six boolean symptoms and the
number of days symptomatic.
"""
import os
import numpy as np

from ai_engine.trainer import train_and_save, RANDOM_SEED
from ai_engine.symptom.rules import classify

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
FEATURE_ORDER = ["temperature", "cough", "sore_throat", "runny_nose", "body_ache", "fatigue", "headache", "days_of_symptoms"]


def _generate_dataset(n_samples: int = 5000, noise_rate: float = 0.05):
    rng = np.random.default_rng(RANDOM_SEED)

    is_feverish = rng.integers(0, 2, n_samples)
    temperature = np.where(
        is_feverish == 1,
        rng.normal(101.5, 1.3, n_samples),
        rng.normal(98.3, 0.6, n_samples),
    )
    temperature = np.clip(temperature, 95.0, 106.0)

    cough = rng.binomial(1, 0.4, n_samples)
    sore_throat = rng.binomial(1, 0.35, n_samples)
    runny_nose = rng.binomial(1, 0.35, n_samples)
    body_ache = rng.binomial(1, 0.3, n_samples)
    fatigue = rng.binomial(1, 0.35, n_samples)
    headache = rng.binomial(1, 0.3, n_samples)
    days_of_symptoms = rng.integers(0, 11, n_samples)

    labels = np.array([
        classify(t, c, s, r, b, f, h, d)
        for t, c, s, r, b, f, h, d in zip(
            temperature, cough, sore_throat, runny_nose, body_ache, fatigue, headache, days_of_symptoms
        )
    ])

    flip_mask = rng.random(n_samples) < noise_rate
    classes = np.array(["Healthy", "Common Cold", "Fever - Monitor", "Influenza (Flu)"])
    random_labels = rng.choice(classes, size=n_samples)
    labels = np.where(flip_mask, random_labels, labels)

    X = np.column_stack([temperature, cough, sore_throat, runny_nose, body_ache, fatigue, headache, days_of_symptoms])
    return X, labels


def train_and_save_model(model_path: str = MODEL_PATH):
    return train_and_save(_generate_dataset, model_path, FEATURE_ORDER, max_depth=10)


if __name__ == "__main__":
    train_and_save_model()
