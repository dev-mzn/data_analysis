# Live Roulette Row-Order Analysis

Safety note: Roulette outcomes are independent by theory. This tool detects historical state behaviour and recent pattern pressure only. It does not guarantee future outcomes.

## Ingestion Correction

The live CSV must be interpreted by row order:

- Top valid `number` row = latest outcome.
- Bottom valid `number` row = oldest outcome.
- Backtesting reverses the cleaned rows internally so predictions walk oldest to newest.
- The `number` column is the source of truth.
- Repeated timestamps are allowed because backfilled rows can share the same date/time.
- No dedupe is applied.

Example:

```csv
table_id,number,settled_at
EVO_LIGHTNING,7,2026-05-24 10:21:00+00:00
EVO_LIGHTNING,7,2026-05-24 10:21:00+00:00
EVO_LIGHTNING,8,2026-05-24 10:20:00+00:00
```

Engine chronology becomes:

```text
[8, 7, 7]
```

The two `7` rows are kept. They are not duplicates for engine purposes because row position in the CSV is the event order.

## Current Latest-500 Row-Order Backtest

Generated from:

```text
reports/lightning_roulette_recent500_row_order/summary_report.json
reports/lightning_roulette_recent500_row_order/prediction_log.csv
```

Summary:

| Group | Hits | Hit Rate | Baseline | Edge | ROI |
|---:|---:|---:|---:|---:|---:|
| 5 | 316/500 | 0.632 | 0.135 | +0.497 | +3.550 |
| 8 | 377/500 | 0.754 | 0.216 | +0.538 | +2.393 |
| 10 | 406/500 | 0.812 | 0.270 | +0.542 | +1.923 |
| 12 | 429/500 | 0.858 | 0.324 | +0.534 | +1.574 |
| 15 | 450/500 | 0.900 | 0.405 | +0.495 | +1.160 |
| 18 | 461/500 | 0.922 | 0.486 | +0.436 | +0.844 |

Best group size by edge/ROI from this report: `10`.

## Layer Strength

Layer-only Top-12 performance:

| Layer | Top-12 Hit Rate | Top-12 Edge |
|---|---:|---:|
| Pattern | 0.916 | +0.592 |
| Adaptive layer performance | 0.360 | +0.036 |
| Factor pressure | 0.338 | +0.014 |
| Similar state | 0.338 | +0.014 |
| Wheel/sector/arc | 0.322 | -0.002 |
| Hot/gap | 0.306 | -0.018 |

## What Looks Weak

1. `hot_gap` is weak in this row-order run. It underperforms baseline at Top 5, Top 8, and Top 12.
2. `wheel_sector_arc` is roughly flat to slightly weak at Top 12.
3. `factor_pressure` is only slightly above baseline. It appears useful as supporting evidence, not as the main driver.
4. Candidate explanations were too broad in terminal output: many numbers were selected because they matched common high-pressure values like colour, column, dozen, or low/high. These factors cover many numbers, so they should not dominate by themselves.
5. Pattern explanations previously showed nonsensical labels such as `numeric increasing on colour`. That has been fixed so numeric rhythm patterns only attach to the exact number dimension.

## Current Interpretation

The current row-order report says the `pattern` layer is carrying most of the apparent edge. That may be because the source includes repeated/backfilled historical blocks in row order. This is not necessarily wrong if the live stream genuinely replays those blocks, but it means we should avoid tuning weights blindly from aggregate hit rate alone.

Recommended next adjustment:

- Keep original weights for now.
- Add a pattern-family diagnostic that separates exact symbolic patterns from repeated backfill/block-memory behaviour.
- Cap pattern contribution when the same pattern family dominates too many predictions.
- Use live terminal hit/miss tracking to validate against newly entered spins, because that is the cleanest test of whether the current state logic survives outside the existing CSV history.
