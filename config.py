from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "pipeline.db"
MODEL_PATH = BASE_DIR / "models" / "model.joblib"
SCHEDULE_MINUTES = 5

# Feature columns (Iris dataset)
FEATURES = ["sepal_length", "sepal_width", "petal_length", "petal_width"]
