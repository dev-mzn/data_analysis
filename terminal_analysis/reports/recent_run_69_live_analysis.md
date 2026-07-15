# Live / Non-Backfill Generic Selection Analysis Report

**Run ID:** `recent_run_69`
**Generated At:** `2026-07-05T19:47:44`
**CSV Path:** `/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/data_analysis/data/lightning_roulette_live.csv`
**Report Type:** `live_analysis`

## Executive Summary

| Metric | Value |
|---|---:|
| Groups analysed | 7 |
| Total spins analysed | 741 |
| Selections generated | 31 |
| Spin attempts evaluated while selection was active | 703 |
| Wins | 24 |
| Losses | 679 |
| Win rate per evaluated spin | 3.41% |
| Average spins until win | 29.29 |
| Average losses before win | 28.29 |

**Longest losses before win:** `72`

- Group: `recent_spin_5`
- Source: `recent_spin`
- Selection Group: `RECENT_TWO_SUM`
- Numbers: `[1]`

## Losses Before Win Distribution

| Losses Before Win | Count | Visual |
|---:|---:|---|
| 0 | 2 | `████████████████████` |
| 3 | 3 | `██████████████████████████████` |
| 6 | 1 | `██████████` |
| 7 | 2 | `████████████████████` |
| 10 | 3 | `██████████████████████████████` |
| 13 | 2 | `████████████████████` |
| 18 | 1 | `██████████` |
| 19 | 1 | `██████████` |
| 22 | 1 | `██████████` |
| 26 | 1 | `██████████` |
| 41 | 1 | `██████████` |
| 43 | 2 | `████████████████████` |
| 50 | 1 | `██████████` |
| 59 | 1 | `██████████` |
| 68 | 1 | `██████████` |
| 72 | 1 | `██████████` |

## Group Summary

| Group | Source | Spins | Selections | Attempts | Wins | Losses | Win Rate | Avg Losses Before Win | Longest Losses Before Win | Best Selection | Risky Selection |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| recent_spin_1 | recent_spin | 71 | 4 | 66 | 3 | 63 | 4.55% | 21.00 | 41 | RECENT_TWO_SUM `[26]` Edge<=8=+11.48% | RECENT_TWO_SUM `[11]` Edge<=8=-21.85% |
| recent_spin_2 | recent_spin | 64 | 4 | 59 | 3 | 56 | 5.08% | 18.67 | 26 | RECENT_TWO_SUM `[6]` Edge<=8=+78.15% | RECENT_TWO_SUM `[8]` Edge<=8=-21.85% |
| recent_spin_3 | recent_spin | 231 | 8 | 222 | 7 | 215 | 3.15% | 30.71 | 50 | RECENT_TWO_SUM `[9]` Edge<=8=+78.15% | RECENT_TWO_SUM `[14]` Edge<=8=-21.85% |
| recent_spin_5 | recent_spin | 109 | 5 | 103 | 4 | 99 | 3.88% | 24.75 | 72 | RECENT_TWO_SUM `[29]` Edge<=8=+78.15% | RECENT_TWO_SUM `[1]` Edge<=8=-21.85% |
| recent_spin_7 | recent_spin | 89 | 2 | 86 | 1 | 85 | 1.16% | 85.00 | 67 | RECENT_TWO_SUM `[0]` Edge<=8=-21.85% | RECENT_TWO_SUM `[0]` Edge<=8=-21.85% |
| recent_spin_9 | recent_spin | 156 | 5 | 150 | 4 | 146 | 2.67% | 36.50 | 68 | RECENT_TWO_SUM `[4]` Edge<=8=+78.15% | RECENT_TWO_SUM `[6]` Edge<=8=-21.85% |
| recent_spin_12 | recent_spin | 21 | 3 | 17 | 2 | 15 | 11.76% | 7.50 | 7 | RECENT_TWO_SUM `[2]` Edge<=8=+78.15% | RECENT_TWO_SUM `[21]` Edge<=8=-21.85% |

## Groups With Highest Losses Before Win

| Rank | Group | Source | Longest Losses Before Win | Avg Losses Before Win | Wins | Losses | Selection Numbers At Worst Point |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | recent_spin_5 | recent_spin | 72 | 24.75 | 4 | 99 | `[1]` |
| 2 | recent_spin_9 | recent_spin | 68 | 36.50 | 4 | 146 | `[6]` |
| 3 | recent_spin_7 | recent_spin | 67 | 85.00 | 1 | 85 | `[12]` |
| 4 | recent_spin_3 | recent_spin | 50 | 30.71 | 7 | 215 | `[14]` |
| 5 | recent_spin_1 | recent_spin | 41 | 21.00 | 3 | 63 | `[26]` |
| 6 | recent_spin_2 | recent_spin | 26 | 18.67 | 3 | 56 | `[3]` |
| 7 | recent_spin_12 | recent_spin | 7 | 7.50 | 2 | 15 | `[14]` |

## Selection Timeline

This section shows each completed selection lifecycle: selection generated, losses recorded, then win.

### recent_spin_1

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | RECENT_TWO_SUM | `[26]` | 26 | 6 |
| 2 | RECENT_TWO_SUM | `[26]` | 26 | 10 |
| 3 | RECENT_TWO_SUM | `[26]` | 26 | 41 |

### recent_spin_2

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | RECENT_TWO_SUM | `[8]` | 8 | 13 |
| 2 | RECENT_TWO_SUM | `[6]` | 6 | 7 |
| 3 | RECENT_TWO_SUM | `[13]` | 13 | 10 |

### recent_spin_3

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | RECENT_TWO_SUM | `[28]` | 28 | 19 |
| 2 | RECENT_TWO_SUM | `[14]` | 14 | 50 |
| 3 | RECENT_TWO_SUM | `[9]` | 9 | 0 |
| 4 | RECENT_TWO_SUM | `[0]` | 0 | 43 |
| 5 | RECENT_TWO_SUM | `[12]` | 12 | 26 |
| 6 | RECENT_TWO_SUM | `[15]` | 15 | 43 |
| 7 | RECENT_TWO_SUM | `[34]` | 34 | 13 |

### recent_spin_5

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | RECENT_TWO_SUM | `[1]` | 1 | 72 |
| 2 | RECENT_TWO_SUM | `[22]` | 22 | 3 |
| 3 | RECENT_TWO_SUM | `[29]` | 29 | 0 |
| 4 | RECENT_TWO_SUM | `[35]` | 35 | 22 |

### recent_spin_7

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | RECENT_TWO_SUM | `[0]` | 0 | 18 |

### recent_spin_9

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | RECENT_TWO_SUM | `[5]` | 5 | 10 |
| 2 | RECENT_TWO_SUM | `[4]` | 4 | 3 |
| 3 | RECENT_TWO_SUM | `[34]` | 34 | 59 |
| 4 | RECENT_TWO_SUM | `[6]` | 6 | 68 |

### recent_spin_12

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | RECENT_TWO_SUM | `[14]` | 14 | 7 |
| 2 | RECENT_TWO_SUM | `[2]` | 2 | 3 |

## Interpretation And Next Actions

### Focus Candidates

- `RECENT_TWO_SUM` -> `[9]`: wins `1`, losses `0`, average losses before win `0.00`, longest losses before win `0`, edge within 8 `+78.15%`.
- `RECENT_TWO_SUM` -> `[29]`: wins `1`, losses `0`, average losses before win `0.00`, longest losses before win `0`, edge within 8 `+78.15%`.
- `RECENT_TWO_SUM` -> `[22]`: wins `1`, losses `3`, average losses before win `3.00`, longest losses before win `3`, edge within 8 `+78.15%`.
- `RECENT_TWO_SUM` -> `[4]`: wins `1`, losses `9`, average losses before win `3.00`, longest losses before win `3`, edge within 8 `+78.15%`.
- `RECENT_TWO_SUM` -> `[2]`: wins `1`, losses `3`, average losses before win `3.00`, longest losses before win `3`, edge within 8 `+78.15%`.
- `RECENT_TWO_SUM` -> `[6]`: wins `1`, losses `7`, average losses before win `7.00`, longest losses before win `7`, edge within 8 `+78.15%`.
- `RECENT_TWO_SUM` -> `[14]`: wins `1`, losses `7`, average losses before win `7.00`, longest losses before win `7`, edge within 8 `+78.15%`.
- `RECENT_TWO_SUM` -> `[26]`: wins `3`, losses `57`, average losses before win `19.00`, longest losses before win `41`, edge within 8 `+11.48%`.
- `RECENT_TWO_SUM` -> `[11]`: wins `0`, losses `6`, average losses before win `0.00`, longest losses before win `0`, edge within 8 `-21.85%`.
- `RECENT_TWO_SUM` -> `[3]`: wins `0`, losses `26`, average losses before win `0.00`, longest losses before win `0`, edge within 8 `-21.85%`.

### Avoid / Treat Carefully

- `RECENT_TWO_SUM` -> `[1]`: wins `1`, losses `72`, average losses before win `72.00`, longest losses before win `72`, edge within 8 `-21.85%`.
- `RECENT_TWO_SUM` -> `[6]`: wins `1`, losses `68`, average losses before win `68.00`, longest losses before win `68`, edge within 8 `-21.85%`.
- `RECENT_TWO_SUM` -> `[34]`: wins `1`, losses `59`, average losses before win `59.00`, longest losses before win `59`, edge within 8 `-21.85%`.
- `RECENT_TWO_SUM` -> `[14]`: wins `1`, losses `50`, average losses before win `50.00`, longest losses before win `50`, edge within 8 `-21.85%`.
- `RECENT_TWO_SUM` -> `[0]`: wins `1`, losses `43`, average losses before win `43.00`, longest losses before win `43`, edge within 8 `-21.85%`.
- `RECENT_TWO_SUM` -> `[15]`: wins `1`, losses `43`, average losses before win `43.00`, longest losses before win `43`, edge within 8 `-21.85%`.
- `RECENT_TWO_SUM` -> `[12]`: wins `1`, losses `26`, average losses before win `26.00`, longest losses before win `26`, edge within 8 `-21.85%`.
- `RECENT_TWO_SUM` -> `[35]`: wins `1`, losses `22`, average losses before win `22.00`, longest losses before win `22`, edge within 8 `-21.85%`.
- `RECENT_TWO_SUM` -> `[28]`: wins `1`, losses `19`, average losses before win `19.00`, longest losses before win `19`, edge within 8 `-21.85%`.
- `RECENT_TWO_SUM` -> `[0]`: wins `1`, losses `18`, average losses before win `18.00`, longest losses before win `18`, edge within 8 `-21.85%`.

### Important Notes

- This report is generic selection-based reporting, not terminal-based reporting.
- `Selections generated` means a new number set was created by the current strategy.
- `Attempts` means spins checked while that selection was active.
- `Losses before win` is the key metric: how many misses occurred before the selected numbers hit.
- `Live analysis` and `Back-fill analysis` should be judged separately.
- Very small groups should not be trusted independently.
