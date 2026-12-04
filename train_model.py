"""Train a simple classifier on Iris and save it to models/model.joblib."""
import joblib
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from config import MODEL_PATH


def main() -> None:
    data = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        data.data, data.target, test_size=0.2, random_state=42, stratify=data.target
    )
    model = RandomForestClassifier(n_estimators=100, random_state=42).fit(X_train, y_train)
    print(f"Test accuracy: {model.score(X_test, y_test):.3f}")

    MODEL_PATH.parent.mkdir(exist_ok=True)
    joblib.dump({"model": model, "classes": list(data.target_names)}, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
