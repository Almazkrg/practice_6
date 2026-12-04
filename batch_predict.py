"""Batch prediction job.

1. connect to the DB
2. read input rows that have no prediction yet
3. load the trained model
4. generate predictions
5. write them into the predictions table
"""
import logging
import sqlite3
from datetime import datetime, timezone

import joblib
import pandas as pd

from config import DB_PATH, FEATURES, MODEL_PATH

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("batch_predict")


def run_batch() -> int:
    """Run one batch. Returns the number of predictions written."""
    with sqlite3.connect(DB_PATH) as conn:
        # Only rows not yet predicted -> job is idempotent and safe to re-run.
        df = pd.read_sql_query(
            f"""
            SELECT i.id, {', '.join('i.' + f for f in FEATURES)}
            FROM input_data i
            LEFT JOIN predictions p ON p.id = i.id
            WHERE p.id IS NULL
            """,
            conn,
        )
        if df.empty:
            log.info("No new rows to predict.")
            return 0

        artifact = joblib.load(MODEL_PATH)
        model, classes = artifact["model"], artifact["classes"]

        preds = model.predict(df[FEATURES].values)
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        records = [(int(i), classes[int(p)], now) for i, p in zip(df["id"], preds)]

        conn.executemany(
            "INSERT INTO predictions (id, prediction, prediction_timestamp) VALUES (?, ?, ?)",
            records,
        )
    log.info("Wrote %d predictions.", len(records))
    return len(records)


if __name__ == "__main__":
    run_batch()
