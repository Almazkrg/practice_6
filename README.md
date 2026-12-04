# Practical Task 7: Batch Prediction Pipeline

A small end-to-end batch ML system: **DB → model → predictions back to DB**, on a schedule.

- **Dataset:** Iris (via scikit-learn) · **Model:** RandomForestClassifier · **DB:** SQLite

## Structure
| File | Purpose |
|---|---|
| `config.py` | Paths, feature names, schedule interval |
| `init_db.py` | Creates `input_data` and `predictions` tables, inserts sample rows |
| `train_model.py` | Trains and saves `models/model.joblib` |
| `batch_predict.py` | The batch job (read → load model → predict → write) |
| `scheduler.py` | APScheduler runner, every 5 minutes |
| `crontab.example` | Cron alternative |

## Schema
```
input_data(id, sepal_length, sepal_width, petal_length, petal_width)
predictions(id, prediction, prediction_timestamp)   -- id = input_data.id
```

## Run
```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

python train_model.py          # 1. train + save model
python init_db.py --rows 20    # 2. create DB + seed data
python batch_predict.py        # 3. one manual run
python scheduler.py            # 4. run automatically every 5 min
```
To simulate new data arriving, run `python init_db.py --rows 10` while the scheduler is running; the next tick predicts only the new rows.

Using cron instead of `scheduler.py`: see `crontab.example`.

## Check results
```bash
sqlite3 pipeline.db "SELECT * FROM predictions ORDER BY id DESC LIMIT 10;"
```

![alt text](image.png)





## Design notes
- The job selects only rows **without a prediction** (`LEFT JOIN ... WHERE p.id IS NULL`), so it is idempotent and never duplicates results.
- Reads and writes happen in one transaction; a failure leaves no partial output.
- The scheduler catches exceptions so one failed run doesn't stop future runs.
