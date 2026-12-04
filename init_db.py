"""Create the database schema and seed input_data with sample rows.

Usage: python init_db.py [--rows N]
Each run inserts N new rows, so you can re-run it to simulate fresh data arriving.
"""
import argparse
import random
import sqlite3

from sklearn.datasets import load_iris

from config import DB_PATH, FEATURES

SCHEMA = """
CREATE TABLE IF NOT EXISTS input_data (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    sepal_length REAL NOT NULL,
    sepal_width  REAL NOT NULL,
    petal_length REAL NOT NULL,
    petal_width  REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS predictions (
    id                   INTEGER PRIMARY KEY,   -- same id as input_data.id
    prediction           TEXT NOT NULL,
    prediction_timestamp TEXT NOT NULL,
    FOREIGN KEY (id) REFERENCES input_data(id)
);
"""


def main(rows: int) -> None:
    iris = load_iris(as_frame=True).frame
    sample = iris.sample(n=min(rows, len(iris)), random_state=random.randint(0, 10_000))
    with sqlite3.connect(DB_PATH) as conn:
        conn.executescript(SCHEMA)
        placeholders = ", ".join("?" * len(FEATURES))
        conn.executemany(
            f"INSERT INTO input_data ({', '.join(FEATURES)}) VALUES ({placeholders})",
            sample.iloc[:, :4].values.tolist(),
        )
    print(f"Database ready at {DB_PATH}; inserted {len(sample)} rows into input_data.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--rows", type=int, default=20)
    main(p.parse_args().rows)
