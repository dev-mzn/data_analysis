# Live / Non-Backfill Generic Selection Analysis Report

**Run ID:** `recent_run_37`
**Generated At:** `2026-06-30T23:31:26`
**CSV Path:** `/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/data_analysis/data/lightning_roulette_live.csv`
**Report Type:** `live_analysis`

## Executive Summary

| Metric | Value |
|---|---:|
| Groups analysed | 7 |
| Total spins analysed | 741 |
| Selections generated | 195 |
| Spin attempts evaluated while selection was active | 539 |
| Wins | 193 |
| Losses | 346 |
| Win rate per evaluated spin | 35.81% |
| Average spins until win | 2.79 |
| Average losses before win | 1.79 |

**Longest losses before win:** `16`

- Group: `recent_spin_1`
- Source: `recent_spin`
- Selection Group: `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION`
- Numbers: `[9, 12, 27, 36]`

## Losses Before Win Distribution

| Losses Before Win | Count | Visual |
|---:|---:|---|
| 0 | 73 | `██████████████████████████████` |
| 1 | 46 | `██████████████████` |
| 2 | 24 | `█████████` |
| 3 | 21 | `████████` |
| 4 | 8 | `███` |
| 5 | 7 | `██` |
| 6 | 6 | `██` |
| 7 | 3 | `█` |
| 9 | 1 | `█` |
| 12 | 1 | `█` |
| 13 | 2 | `█` |
| 16 | 1 | `█` |

## Group Summary

| Group | Source | Spins | Selections | Attempts | Wins | Losses | Win Rate | Avg Losses Before Win | Longest Losses Before Win | Best Selection | Risky Selection |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| recent_spin_1 | recent_spin | 71 | 15 | 55 | 15 | 40 | 27.27% | 2.67 | 16 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[1, 2, 3, 5, 6, 7, 9, 12, 14, 16, 18, 21, 25, 27, 36]` Edge<=8=+0.93% | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[9, 12, 27, 36]` Edge<=8=-64.29% |
| recent_spin_2 | recent_spin | 64 | 14 | 49 | 14 | 35 | 28.57% | 2.50 | 13 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[3, 6, 7, 8, 9, 10, 11, 12, 18, 22, 25, 29, 30, 31, 32, 35]` Edge<=8=+0.61% | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[0, 3, 8]` Edge<=8=-53.28% |
| recent_spin_3 | recent_spin | 231 | 71 | 159 | 71 | 88 | 44.65% | 1.24 | 9 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[10, 12, 29, 36]` Edge<=8=+35.71% | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 15, 17, 27, 29, 30, 33]` Edge<=8=-99.61% |
| recent_spin_5 | recent_spin | 109 | 26 | 82 | 26 | 56 | 31.71% | 2.15 | 13 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[2, 5, 11, 33]` Edge<=8=+35.71% | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[1, 2, 3, 5, 6, 8, 9, 11, 12, 16, 24, 26, 33, 34, 35]` Edge<=8=-49.07% |
| recent_spin_7 | recent_spin | 89 | 21 | 67 | 20 | 47 | 29.85% | 2.35 | 12 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[0, 1, 2, 3, 4, 5, 8, 9, 12, 14, 22, 23, 25, 26]` Edge<=8=+1.39% | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[1, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 16, 23, 25, 27, 28, 31, 34, 35]` Edge<=8=-99.85% |
| recent_spin_9 | recent_spin | 156 | 43 | 112 | 43 | 69 | 38.39% | 1.60 | 6 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[5, 10, 14, 28]` Edge<=8=+35.71% | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 17, 21, 22, 25, 27, 33, 35]` Edge<=8=+0.09% |
| recent_spin_12 | recent_spin | 21 | 5 | 15 | 4 | 11 | 26.67% | 2.75 | 5 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[2, 4, 10]` Edge<=8=+46.72% | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 19, 23, 25, 29]` Edge<=8=-99.07% |

## Groups With Highest Losses Before Win

| Rank | Group | Source | Longest Losses Before Win | Avg Losses Before Win | Wins | Losses | Selection Numbers At Worst Point |
|---:|---|---|---:|---:|---:|---:|---|
| 1 | recent_spin_1 | recent_spin | 16 | 2.67 | 15 | 40 | `[9, 12, 27, 36]` |
| 2 | recent_spin_2 | recent_spin | 13 | 2.50 | 14 | 35 | `[0, 3, 8]` |
| 3 | recent_spin_5 | recent_spin | 13 | 2.15 | 26 | 56 | `[1, 2, 3, 5, 6, 8, 9, 11, 12, 16, 24, 26, 33, 34, 35]` |
| 4 | recent_spin_7 | recent_spin | 12 | 2.35 | 20 | 47 | `[3, 9, 10, 28]` |
| 5 | recent_spin_3 | recent_spin | 9 | 1.24 | 71 | 88 | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 15, 17, 27, 29, 30, 33]` |
| 6 | recent_spin_9 | recent_spin | 6 | 1.60 | 43 | 69 | `[1, 3, 5, 8, 10, 14, 23, 24, 28]` |
| 7 | recent_spin_12 | recent_spin | 5 | 2.75 | 4 | 11 | `[2, 4, 10]` |

## Selection Timeline

This section shows each completed selection lifecycle: selection generated, losses recorded, then win.

### recent_spin_1

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[9, 12, 27, 36]` | 9 | 16 |
| 2 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 21, 24, 26, 28, 31, 35]` | 26 | 0 |
| 3 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 21, 26, 28, 31, 35]` | 15 | 0 |
| 4 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 15, 16, 21, 26, 28, 31]` | 15 | 5 |
| 5 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 5, 6, 8, 9, 10, 11, 15, 22, 24, 25, 26, 30, 31, 33]` | 22 | 3 |
| 6 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 21, 22, 24, 25, 30, 33, 35]` | 30 | 0 |
| 7 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 21, 22, 25, 30, 33, 35]` | 7 | 0 |
| 8 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 14, 15, 21, 22, 30, 33, 35]` | 14 | 1 |
| 9 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 21, 22, 30, 35]` | 5 | 4 |
| 10 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 9, 10, 12, 14, 16, 25, 27, 30, 36]` | 9 | 2 |
| 11 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 7, 9, 12, 14, 16, 18, 21, 25, 27, 36]` | 9 | 2 |
| 12 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 21, 22, 25, 29, 36]` | 7 | 1 |
| 13 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 5, 6, 7, 8, 9, 10, 12, 14, 18, 21, 22, 23, 29, 36]` | 22 | 4 |
| 14 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 22, 23, 26, 27, 29, 32]` | 4 | 0 |
| 15 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 6, 7, 8, 9, 11, 12, 16, 22, 23, 26, 27, 32]` | 27 | 2 |

### recent_spin_2

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 3, 8]` | 8 | 13 |
| 2 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 24, 27, 30, 34, 35, 36]` | 4 | 3 |
| 3 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 18, 19, 27, 30, 32, 35, 36]` | 3 | 1 |
| 4 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 14, 18, 19, 21, 30, 32, 35]` | 7 | 0 |
| 5 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 14, 18, 19, 20, 21, 32, 35]` | 7 | 7 |
| 6 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 15, 20, 23, 27, 28, 30, 31, 36]` | 27 | 1 |
| 7 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[3, 5, 7, 8, 9, 10, 11, 12, 13, 15, 20, 23, 27, 28, 30, 31, 36]` | 5 | 2 |
| 8 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 5, 7, 8, 9, 10, 11, 12, 13, 22, 23, 25, 27, 28, 30, 31, 36]` | 30 | 2 |
| 9 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 5, 7, 8, 9, 10, 11, 12, 13, 22, 25, 27, 28, 30, 31, 32, 35]` | 32 | 0 |
| 10 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 5, 8, 9, 10, 11, 12, 13, 22, 25, 27, 28, 30, 31, 32, 35]` | 35 | 1 |
| 11 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 18, 22, 25, 28, 30, 32, 35]` | 22 | 0 |
| 12 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 18, 22, 28, 30, 31, 32, 35]` | 31 | 1 |
| 13 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[3, 6, 7, 8, 9, 10, 11, 12, 18, 22, 25, 29, 30, 31, 32, 35]` | 12 | 4 |
| 14 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 18, 21, 22, 25, 29, 31, 33, 35, 36]` | 7 | 0 |

### recent_spin_3

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[10, 12, 29, 36]` | 29 | 1 |
| 2 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[5, 10, 12, 15, 29, 35, 36]` | 10 | 1 |
| 3 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[4, 5, 10, 11, 12, 15, 29, 32, 33, 35, 36]` | 29 | 2 |
| 4 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[4, 5, 6, 9, 10, 11, 12, 14, 15, 18, 26, 29, 32, 33, 35, 36]` | 4 | 3 |
| 5 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 4, 5, 6, 9, 10, 11, 12, 14, 18, 26, 27, 29, 31, 32, 33, 34, 35]` | 32 | 0 |
| 6 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 4, 5, 6, 9, 10, 11, 12, 14, 18, 26, 27, 29, 31, 32, 34]` | 10 | 1 |
| 7 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 14, 18, 27, 28, 29, 31, 32, 34]` | 10 | 1 |
| 8 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 16, 23, 27, 28, 31, 32, 34]` | 27 | 0 |
| 9 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 16, 23, 27, 28, 31, 32]` | 8 | 1 |
| 10 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 16, 23, 27, 28, 30, 32]` | 28 | 1 |
| 11 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 3, 4, 6, 8, 9, 10, 11, 12, 16, 23, 27, 28, 30]` | 30 | 1 |
| 12 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 16, 23, 27, 28, 30]` | 27 | 0 |
| 13 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 8, 9, 10, 11, 12, 23, 27, 28, 30]` | 9 | 2 |
| 14 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 18, 23, 27, 28, 30, 31, 33]` | 11 | 0 |
| 15 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 6, 8, 9, 10, 11, 18, 23, 27, 28, 30, 31, 33]` | 33 | 0 |
| 16 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 6, 7, 9, 10, 11, 18, 27, 30, 31, 33]` | 2 | 0 |
| 17 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 6, 7, 9, 10, 11, 12, 18, 27, 31, 33, 36]` | 27 | 2 |
| 18 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 18, 27, 31, 33, 34, 35, 36]` | 11 | 0 |
| 19 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 18, 27, 31, 33, 34, 35, 36]` | 27 | 0 |
| 20 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 17, 18, 27, 33, 34, 35, 36]` | 4 | 0 |
| 21 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 15, 17, 27, 34, 35, 36]` | 11 | 1 |
| 22 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 17, 27, 30, 34, 35]` | 5 | 1 |
| 23 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 17, 27, 29, 30, 35]` | 11 | 0 |
| 24 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 15, 17, 27, 29, 30, 33]` | 9 | 9 |
| 25 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[3, 4, 5, 8, 9, 10, 11, 12, 14, 22, 23, 26, 28, 32, 33, 35]` | 23 | 2 |
| 26 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 14, 23, 25, 28, 30, 32, 35]` | 2 | 1 |
| 27 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 8, 9, 10, 11, 12, 14, 22, 23, 25, 28, 30, 32, 34, 35]` | 8 | 0 |
| 28 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 8, 9, 10, 11, 12, 14, 15, 22, 23, 25, 28, 30, 32, 34]` | 8 | 0 |
| 29 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 8, 9, 10, 12, 15, 22, 23, 25, 28, 30, 34]` | 6 | 0 |
| 30 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 15, 20, 22, 23, 25, 30, 34]` | 22 | 0 |
| 31 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 15, 20, 22, 23, 25, 34]` | 12 | 1 |
| 32 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 11, 12, 15, 20, 22, 34]` | 12 | 3 |
| 33 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 4, 6, 7, 8, 10, 11, 12, 20, 22, 29, 30, 31]` | 11 | 1 |
| 34 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 4, 5, 6, 8, 10, 11, 12, 13, 17, 22, 29, 30, 31]` | 6 | 0 |
| 35 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 17, 29, 30, 31]` | 13 | 0 |
| 36 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 17, 29, 30, 31]` | 10 | 1 |
| 37 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 6, 9, 10, 11, 12, 13, 17, 29, 31, 34, 36]` | 10 | 1 |
| 38 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 17, 20, 31, 34, 36]` | 5 | 4 |
| 39 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 19, 20, 22, 27, 30, 31, 34, 36]` | 12 | 0 |
| 40 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 7, 8, 9, 10, 12, 19, 20, 22, 27, 30, 34, 36]` | 12 | 0 |
| 41 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 7, 8, 9, 10, 12, 19, 20, 22, 27, 30, 36]` | 19 | 0 |
| 42 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 19, 22, 27, 30, 36]` | 7 | 4 |
| 43 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 15, 17, 19, 20, 27]` | 10 | 3 |
| 44 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 14, 15, 17, 19, 20, 28, 29, 35]` | 14 | 1 |
| 45 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 15, 17, 20, 23, 28, 29, 30, 35]` | 14 | 1 |
| 46 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 7, 8, 9, 10, 12, 14, 23, 25, 28, 29, 30, 35]` | 29 | 1 |
| 47 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 4, 5, 8, 9, 10, 12, 14, 23, 25, 28, 29, 30, 35, 36]` | 9 | 0 |
| 48 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 8, 9, 10, 12, 14, 23, 25, 29, 30, 35, 36]` | 2 | 0 |
| 49 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 8, 9, 10, 12, 14, 23, 25, 29, 30, 36]` | 3 | 0 |
| 50 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 6, 9, 10, 12, 14, 16, 25, 29, 30, 36]` | 25 | 3 |
| 51 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 21, 24, 25, 29, 32, 36]` | 36 | 0 |
| 52 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 16, 21, 24, 25, 32, 36]` | 25 | 2 |
| 53 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 21, 24, 25, 30, 32, 34, 36]` | 30 | 3 |
| 54 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[3, 4, 5, 7, 8, 9, 10, 12, 14, 21, 25, 26, 28, 30, 34, 35, 36]` | 9 | 1 |
| 55 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[3, 4, 5, 7, 8, 9, 10, 11, 12, 14, 21, 25, 26, 28, 30, 34, 35]` | 5 | 1 |
| 56 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 21, 24, 25, 26, 28, 30, 34, 35]` | 35 | 0 |
| 57 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 21, 24, 26, 28, 30, 35]` | 12 | 3 |
| 58 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 12, 14, 16, 21, 23, 24, 35, 36]` | 6 | 1 |
| 59 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 4, 5, 6, 7, 8, 12, 13, 14, 16, 21, 23, 24, 35, 36]` | 13 | 0 |
| 60 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 4, 5, 6, 7, 8, 12, 13, 14, 16, 21, 23, 24, 34, 35, 36]` | 2 | 0 |
| 61 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 4, 5, 6, 7, 8, 12, 13, 14, 16, 18, 21, 23, 34, 36]` | 21 | 1 |
| 62 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 4, 5, 6, 7, 8, 11, 12, 13, 14, 18, 21, 23, 33, 34]` | 6 | 5 |
| 63 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 4, 5, 6, 7, 8, 10, 11, 12, 15, 18, 19, 21, 23, 24, 31, 32, 33, 34]` | 18 | 3 |
| 64 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 4, 5, 6, 7, 8, 10, 11, 12, 15, 18, 19, 22, 23, 24, 31, 32, 35]` | 19 | 0 |
| 65 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 4, 5, 6, 7, 8, 10, 11, 12, 15, 18, 19, 22, 24, 32, 33, 35]` | 35 | 0 |
| 66 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 5, 6, 7, 8, 11, 12, 15, 18, 19, 22, 24, 33, 35]` | 24 | 3 |
| 67 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 4, 6, 7, 8, 10, 11, 12, 18, 19, 22, 24, 28, 33, 34, 35]` | 22 | 0 |
| 68 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 4, 6, 7, 8, 10, 11, 12, 18, 19, 22, 24, 28, 33, 34, 35]` | 8 | 3 |
| 69 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 7, 8, 9, 10, 12, 13, 19, 22, 24, 25, 28, 29, 34]` | 13 | 0 |
| 70 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 7, 8, 9, 10, 12, 13, 19, 22, 24, 25, 28, 29, 34]` | 1 | 1 |
| 71 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 13, 19, 22, 25, 29, 31]` | 22 | 7 |

### recent_spin_5

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 5, 11, 33]` | 33 | 6 |
| 2 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 8, 9, 11, 12, 16, 24, 26, 33, 34, 35]` | 26 | 0 |
| 3 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 8, 9, 11, 12, 16, 24, 26, 33, 34, 35]` | 5 | 13 |
| 4 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 5, 8, 9, 10, 11, 12, 13, 14, 23, 24, 27, 28, 31, 36]` | 8 | 2 |
| 5 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 19, 23, 24, 27, 28, 30, 31, 36]` | 10 | 1 |
| 6 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 14, 18, 19, 24, 27, 30, 31]` | 14 | 2 |
| 7 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 14, 18, 19, 21, 23, 24, 30]` | 8 | 1 |
| 8 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 18, 21, 23, 30]` | 7 | 0 |
| 9 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 18, 21, 23]` | 16 | 0 |
| 10 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 21, 23]` | 6 | 3 |
| 11 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 17, 23, 25, 29, 33]` | 17 | 1 |
| 12 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 17, 23, 25, 29, 33, 35]` | 5 | 0 |
| 13 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 4, 5, 6, 8, 9, 10, 11, 12, 16, 17, 23, 25, 29, 33, 35]` | 25 | 0 |
| 14 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 4, 5, 6, 8, 9, 10, 11, 12, 17, 23, 25, 29, 33, 35]` | 25 | 4 |
| 15 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 4, 5, 6, 7, 9, 10, 11, 12, 17, 20, 25, 30, 31, 35, 36]` | 9 | 0 |
| 16 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 16, 20, 25, 30, 31, 36]` | 11 | 2 |
| 17 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 15, 16, 20, 25, 30, 31, 32, 36]` | 0 | 2 |
| 18 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 3, 4, 5, 6, 8, 9, 10, 11, 13, 15, 16, 22, 25, 26, 28, 31, 32]` | 3 | 5 |
| 19 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 3, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 21, 22, 26, 28, 29, 34]` | 7 | 0 |
| 20 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 3, 5, 7, 8, 9, 10, 12, 14, 21, 22, 26, 28, 29, 34]` | 0 | 2 |
| 21 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 5, 6, 7, 8, 10, 12, 14, 20, 21, 22, 24, 29, 34]` | 29 | 0 |
| 22 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 6, 7, 8, 10, 12, 20, 21, 22, 24, 29, 34]` | 24 | 6 |
| 23 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 4, 5, 6, 7, 8, 10, 11, 13, 16, 20, 24, 28, 29, 31]` | 31 | 1 |
| 24 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 8, 10, 11, 13, 14, 16, 24, 28, 29, 31]` | 1 | 1 |
| 25 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 8, 10, 11, 13, 14, 16, 24, 28, 31, 33]` | 3 | 0 |
| 26 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 8, 10, 11, 12, 13, 14, 16, 24, 31, 33, 36]` | 14 | 4 |

### recent_spin_7

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[3, 9, 10, 28]` | 3 | 12 |
| 2 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 8, 9, 11, 12, 14, 23, 26, 31, 33, 35]` | 23 | 0 |
| 3 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 8, 9, 11, 12, 14, 23, 25, 26, 33, 35]` | 1 | 1 |
| 4 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 8, 9, 12, 14, 22, 23, 25, 26]` | 12 | 0 |
| 5 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 7, 8, 9, 12, 14, 19, 22, 23, 25, 26]` | 23 | 7 |
| 6 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 4, 6, 7, 8, 10, 12, 17, 19, 20, 21, 23, 28, 34, 35, 36]` | 28 | 6 |
| 7 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 20, 23, 27, 28, 33, 34, 35]` | 11 | 3 |
| 8 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 4, 5, 6, 7, 9, 10, 11, 12, 14, 16, 21, 27, 28, 30, 33, 35]` | 33 | 0 |
| 9 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 4, 5, 6, 7, 9, 10, 11, 12, 14, 16, 21, 27, 28, 30, 33, 35]` | 6 | 1 |
| 10 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 4, 5, 6, 7, 10, 11, 12, 15, 16, 21, 28, 30, 32, 33, 35]` | 0 | 3 |
| 11 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 4, 5, 6, 8, 10, 11, 13, 15, 22, 24, 30, 32, 33]` | 24 | 1 |
| 12 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 5, 6, 7, 8, 9, 11, 13, 15, 20, 22, 24, 32, 33]` | 9 | 1 |
| 13 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 2, 3, 5, 6, 7, 8, 9, 11, 12, 13, 18, 20, 22, 24, 32, 33, 35]` | 6 | 1 |
| 14 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 6, 7, 8, 9, 10, 11, 12, 18, 20, 22, 24, 28, 33, 35]` | 24 | 1 |
| 15 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 6, 7, 8, 9, 10, 11, 12, 18, 20, 24, 26, 28, 33, 35]` | 24 | 3 |
| 16 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 8, 9, 10, 16, 18, 24, 26, 28, 29]` | 16 | 0 |
| 17 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 7, 8, 9, 10, 16, 24, 26, 28, 29]` | 28 | 3 |
| 18 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 23, 24, 26, 28, 29, 35]` | 16 | 1 |
| 19 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 16, 23, 24, 28, 31, 34, 35]` | 10 | 2 |
| 20 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 16, 23, 25, 27, 28, 31, 34, 35]` | 31 | 0 |

### recent_spin_9

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[5, 10, 14, 28]` | 14 | 2 |
| 2 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 5, 8, 10, 14, 23, 24, 28]` | 5 | 6 |
| 3 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 19, 21, 23, 24, 25, 28, 35, 36]` | 3 | 0 |
| 4 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 19, 21, 24, 25, 29, 35, 36]` | 35 | 0 |
| 5 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 9, 10, 12, 19, 21, 25, 29, 35, 36]` | 6 | 2 |
| 6 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 19, 21, 29, 30, 32, 35, 36]` | 2 | 5 |
| 7 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 14, 15, 18, 21, 30, 32, 35]` | 32 | 0 |
| 8 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 13, 14, 15, 18, 21, 30, 32]` | 11 | 0 |
| 9 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 13, 14, 15, 18, 21, 32]` | 13 | 2 |
| 10 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 13, 14, 15, 29, 32]` | 2 | 0 |
| 11 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 9, 10, 11, 13, 15, 29, 32]` | 2 | 2 |
| 12 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 18, 19, 29]` | 19 | 2 |
| 13 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 18, 19, 27, 29, 32]` | 1 | 0 |
| 14 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 6, 7, 8, 9, 10, 11, 12, 18, 19, 27, 29, 32]` | 9 | 0 |
| 15 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 18, 19, 25, 27, 32]` | 4 | 3 |
| 16 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 6, 7, 9, 11, 12, 17, 19, 25, 27, 31, 32, 33]` | 27 | 0 |
| 17 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 6, 7, 9, 11, 17, 19, 25, 27, 31, 32, 33]` | 7 | 3 |
| 18 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 6, 7, 8, 9, 10, 11, 17, 20, 23, 25, 27, 28, 31, 33]` | 23 | 0 |
| 19 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 6, 7, 8, 9, 10, 11, 17, 20, 23, 27, 28, 31]` | 9 | 2 |
| 20 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 4, 7, 8, 9, 10, 11, 20, 23, 24, 27, 28, 31]` | 23 | 0 |
| 21 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 4, 7, 8, 9, 10, 11, 20, 23, 24, 28, 31]` | 28 | 1 |
| 22 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 4, 5, 7, 8, 9, 10, 11, 15, 19, 20, 23, 24, 28, 31]` | 1 | 0 |
| 23 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 4, 5, 6, 7, 8, 9, 10, 15, 17, 19, 20, 23, 24, 28]` | 9 | 3 |
| 24 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 7, 8, 9, 10, 12, 15, 16, 17, 19, 20, 21, 23, 28, 34]` | 17 | 0 |
| 25 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 7, 9, 10, 12, 15, 16, 17, 19, 20, 21, 28, 34]` | 2 | 0 |
| 26 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 5, 6, 7, 9, 10, 12, 16, 17, 19, 21, 28, 34]` | 28 | 6 |
| 27 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 5, 6, 7, 8, 10, 11, 12, 17, 18, 20, 22, 23, 24, 28, 33, 34]` | 12 | 1 |
| 28 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[0, 1, 2, 3, 4, 6, 7, 8, 10, 11, 12, 18, 20, 21, 22, 23, 24, 28, 32, 33]` | 28 | 2 |
| 29 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[4, 6, 7, 8, 10, 11, 12, 18, 21, 22, 23, 24, 28, 31, 32, 33, 36]` | 24 | 1 |
| 30 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[4, 5, 6, 7, 8, 10, 11, 12, 13, 18, 19, 21, 24, 28, 31, 32, 33, 36]` | 18 | 0 |
| 31 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[4, 5, 6, 7, 8, 10, 11, 12, 13, 18, 19, 21, 24, 28, 31, 32, 33, 36]` | 18 | 6 |
| 32 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 5, 6, 7, 8, 10, 11, 13, 17, 18, 19, 20, 22, 24, 29, 30, 32]` | 5 | 2 |
| 33 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 16, 17, 18, 20, 22, 24, 27, 29, 30, 32]` | 5 | 0 |
| 34 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 5, 6, 7, 8, 9, 10, 16, 17, 18, 20, 22, 24, 27, 29]` | 10 | 5 |
| 35 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 17, 21, 22, 25, 27, 33, 35]` | 33 | 4 |
| 36 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 4, 5, 7, 8, 9, 10, 11, 12, 13, 14, 19, 21, 22, 25, 29, 30, 33, 35]` | 11 | 1 |
| 37 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 4, 5, 6, 7, 8, 10, 11, 12, 13, 14, 18, 19, 22, 29, 30, 33, 35]` | 14 | 0 |
| 38 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 4, 5, 6, 7, 8, 10, 11, 13, 14, 18, 19, 22, 29, 30, 31, 33]` | 7 | 0 |
| 39 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 4, 5, 6, 7, 8, 10, 11, 13, 14, 18, 19, 22, 29, 30, 31, 33]` | 29 | 1 |
| 40 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 18, 22, 29, 30, 31, 33, 36]` | 10 | 1 |
| 41 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 18, 19, 22, 29, 31, 35, 36]` | 6 | 3 |
| 42 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 6, 7, 9, 10, 12, 17, 19, 21, 27, 29, 35, 36]` | 10 | 3 |
| 43 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 4, 5, 6, 7, 9, 10, 12, 13, 17, 18, 19, 20, 21, 27, 28, 35]` | 27 | 0 |

### recent_spin_12

| # | Selection Group | Selected Numbers | Winning Number | Losses Before Win |
|---:|---|---|---:|---:|
| 1 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 4, 10]` | 4 | 5 |
| 2 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[2, 4, 5, 6, 7, 9, 10, 11, 15, 21, 27, 32]` | 2 | 5 |
| 3 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 14, 15, 19, 21, 25, 27, 29, 32]` | 3 | 0 |
| 4 | CURRENT_PREVIOUS_COLUMN_STREET_SELECTION | `[1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 14, 19, 21, 25, 29, 32]` | 19 | 0 |

## Interpretation And Next Actions

### Focus Candidates

- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[2, 4, 10]`: wins `1`, losses `5`, average losses before win `5.00`, longest losses before win `5`, edge within 8 `+46.72%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[10, 12, 29, 36]`: wins `1`, losses `1`, average losses before win `1.00`, longest losses before win `1`, edge within 8 `+35.71%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[5, 10, 14, 28]`: wins `1`, losses `2`, average losses before win `2.00`, longest losses before win `2`, edge within 8 `+35.71%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[2, 5, 11, 33]`: wins `1`, losses `6`, average losses before win `6.00`, longest losses before win `6`, edge within 8 `+35.71%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[5, 10, 12, 15, 29, 35, 36]`: wins `1`, losses `1`, average losses before win `1.00`, longest losses before win `1`, edge within 8 `+15.15%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[1, 3, 5, 8, 10, 14, 23, 24, 28]`: wins `1`, losses `6`, average losses before win `6.00`, longest losses before win `6`, edge within 8 `+8.14%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[4, 5, 10, 11, 12, 15, 29, 32, 33, 35, 36]`: wins `1`, losses `2`, average losses before win `2.00`, longest losses before win `2`, edge within 8 `+4.18%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[2, 4, 5, 6, 7, 9, 10, 11, 15, 21, 27, 32]`: wins `1`, losses `5`, average losses before win `5.00`, longest losses before win `5`, edge within 8 `+2.94%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[1, 3, 4, 7, 8, 9, 10, 11, 20, 23, 24, 28, 31]`: wins `1`, losses `1`, average losses before win `1.00`, longest losses before win `1`, edge within 8 `+2.03%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[0, 1, 2, 3, 4, 5, 9, 10, 11, 13, 15, 29, 32]`: wins `1`, losses `2`, average losses before win `2.00`, longest losses before win `2`, edge within 8 `+2.03%`.

### Avoid / Treat Carefully

- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[1, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 16, 23, 25, 27, 28, 31, 34, 35]`: wins `0`, losses `1`, average losses before win `0.00`, longest losses before win `0`, edge within 8 `-99.85%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 15, 17, 27, 29, 30, 33]`: wins `1`, losses `9`, average losses before win `9.00`, longest losses before win `9`, edge within 8 `-99.61%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 14, 19, 23, 25, 29]`: wins `0`, losses `1`, average losses before win `0.00`, longest losses before win `0`, edge within 8 `-99.07%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[9, 12, 27, 36]`: wins `1`, losses `16`, average losses before win `16.00`, longest losses before win `16`, edge within 8 `-64.29%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[3, 9, 10, 28]`: wins `1`, losses `12`, average losses before win `12.00`, longest losses before win `12`, edge within 8 `-64.29%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[0, 3, 8]`: wins `1`, losses `13`, average losses before win `13.00`, longest losses before win `13`, edge within 8 `-53.28%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[1, 2, 3, 5, 6, 8, 9, 11, 12, 16, 24, 26, 33, 34, 35]`: wins `2`, losses `13`, average losses before win `6.50`, longest losses before win `13`, edge within 8 `-49.07%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 17, 21, 22, 25, 27, 33, 35]`: wins `1`, losses `4`, average losses before win `4.00`, longest losses before win `4`, edge within 8 `+0.09%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[1, 2, 4, 5, 6, 7, 8, 10, 11, 12, 15, 18, 19, 21, 23, 24, 31, 32, 33, 34]`: wins `1`, losses `3`, average losses before win `3.00`, longest losses before win `3`, edge within 8 `+0.09%`.
- `CURRENT_PREVIOUS_COLUMN_STREET_SELECTION` -> `[1, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 14, 16, 21, 24, 25, 30, 32, 34, 36]`: wins `1`, losses `3`, average losses before win `3.00`, longest losses before win `3`, edge within 8 `+0.09%`.

### Important Notes

- This report is generic selection-based reporting, not terminal-based reporting.
- `Selections generated` means a new number set was created by the current strategy.
- `Attempts` means spins checked while that selection was active.
- `Losses before win` is the key metric: how many misses occurred before the selected numbers hit.
- `Live analysis` and `Back-fill analysis` should be judged separately.
- Very small groups should not be trusted independently.
