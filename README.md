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
