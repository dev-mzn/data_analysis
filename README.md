# Dynamic Roulette State Scoring Engine

Python analytics and backtesting engine for European roulette outcomes.

Safety note shown by the engine:

> Roulette outcomes are independent by theory. This tool detects historical state behaviour and recent pattern pressure only. It does not guarantee future outcomes.

## Quick Use

```bash
python -m roulette_engine.cli --input "17,34,6,27,13,36,11,30,8,23,10,5,24,16,33,1,20,14,31,9,22,18,29,7,28,12,35,3,26"
```

CSV input uses only the `number` column:

```bash
python -m roulette_engine.cli --csv outcomes.csv
```

Run tests:

```bash
python -m pytest
```

## Standalone API App

Start the separate historical-state API:

```bash
python -m roulette_api.server --host 127.0.0.1 --port 8088
```

Predict from recent outcomes:

```bash
curl -sS http://127.0.0.1:8088/predict \
  -H 'content-type: application/json' \
  -d '{"recent_outcomes":[17,34,6,27,13,36,11,30,8,23,10,5,24,16,33,1,20,14,31,9,22,18,29,7,28,12,35,3,26]}'
```

The API returns the top five ranked candidate numbers plus state features that can feed a later Random Forest, XGBoost, or LightGBM research layer. The response is historical-state evidence, not a guaranteed next-number prediction.

### Live Session Flow

For live use, seed the app once with historical records and the current recent window:

```bash
curl -sS http://127.0.0.1:8088/live/start \
  -H 'content-type: application/json' \
  -d '{
    "session_id":"table-a",
    "historical_records":[0,32,15,19,4,21,2,25,17,34,6,27,13,36,11,30,8,23,10,5,24,16,33,1,20,14,31,9,22,18,29,7,28,12,35,3,26],
    "recent_outcomes":[6,27,13,36,11]
  }'
```

After that, submit only the newest spin:

```bash
curl -sS http://127.0.0.1:8088/live/spin \
  -H 'content-type: application/json' \
  -d '{"session_id":"table-a","number":30}'
```

`/live/spin` checks whether `30` was inside the previous top five, returns `win` or `loss`, appends it to the live history, and returns the next five candidate numbers.

## Upgraded ML Program

The ML layer trains a supervised ensemble from a configured history file. It tests multiple lookback windows, weights the best validation performers, then enters a live loop where you type only the newest spin.

The ensemble can include:

```text
Random Forest classifier, when scikit-learn is installed
Multinomial Naive Bayes for fast categorical state learning
Markov transition model for recent sequence/context learning
```

Create a starter config:

```bash
python -m roulette_ml.cli init-config --path roulette_ml_config.json
```

Example config:

```json
{
  "data_file": "outcomes.csv",
  "source_format": "csv",
  "latest_row_is_latest": true,
  "history_limit": 0,
  "candidate_windows": [10, 15, 25, 40],
  "validation_fraction": 0.25,
  "smoothing": 0.7
}
```

`data_file` can be a CSV with a `number` column or plain comma-separated numbers. Start interactive ML mode:

```bash
python -m roulette_ml.cli live --config roulette_ml_config.json
```

For the live Lightning Roulette feed, use the ready-made config:

```bash
python -m roulette_ml.cli live --config roulette_ml_live_config.json
```

That config reads the known live CSV, removes `Done` rows, uses only the `number` column, reverses top-latest feeds into chronological training order, trains on all records, then waits for your next typed spin. `Latest 10 picked up` is displayed newest-first so it matches the top rows in the source CSV.

The program will:

```text
Loaded N outcomes from outcomes.csv
Latest 10 picked up: [...]
How many numbers should I predict each spin?
Training ML model and choosing best window...
Next 5: [...]
New spin number:
```

After each new spin, it prints `WIN` or `LOSS`, appends the number, updates the online learners, and prints the next configured range of candidate numbers. Random Forest is kept fixed during the live loop for low latency; Naive Bayes and Markov components adapt as new spins arrive.

Replay a terminal run from a known latest-10 anchor:

```bash
python -m roulette_ml.cli replay \
  --config roulette_ml_live_config.json \
  --anchor-latest "25,11,17,3,28,32,23,14,7,4" \
  --spins "8,8,16,8,1,17,17,35,28,7,27,35" \
  --top-n 5
```
