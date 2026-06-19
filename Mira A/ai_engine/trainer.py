"""
ai_engine/trainer.py
-----------------------
Generic "generate data -> train -> evaluate -> save" routine shared by the
blood panel, CBC panel and symptom-checker training scripts. Each domain
only has to supply a dataset-generation function and a feature order list;
this module handles the actual scikit-learn plumbing once, so the three
prediction domains stay consistent and the training code isn't duplicated
three times over.
"""
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

RANDOM_SEED = 42


def train_and_save(generate_dataset_fn, model_path: str, feature_order: list,
                    n_estimators: int = 150, max_depth: int = 8, verbose: bool = True):
    """
    generate_dataset_fn: a no-arg callable returning (X, y) numpy arrays.
    model_path: where to joblib.dump the trained model bundle.
    feature_order: list of feature names, in the same column order as X
                   (stored alongside the model so predictors stay in sync).
    """
    X, y = generate_dataset_fn()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=RANDOM_SEED, stratify=y
    )

    clf = RandomForestClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        random_state=RANDOM_SEED,
        class_weight="balanced",
    )
    clf.fit(X_train, y_train)

    if verbose:
        preds = clf.predict(X_test)
        accuracy = accuracy_score(y_test, preds)
        print(f"[{model_path}] validation accuracy: {accuracy:.3f}")
        print(classification_report(y_test, preds))

    joblib.dump({"model": clf, "feature_order": feature_order}, model_path)
    if verbose:
        print(f"Model saved to {model_path}")
    return clf
