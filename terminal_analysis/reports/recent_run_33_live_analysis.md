# Live / Non-Backfill Terminal Analysis Report

**Run ID:** `recent_run_33`
**Generated At:** `2026-06-30T22:36:47`
**CSV Path:** `/Users/rahkumar32/Documents/00_RAHUL_KUMAR/TECH_PERS/DEV_MZN/data_analysis/data/lightning_roulette_live.csv`
**Report Type:** `live_analysis`

## Executive Summary

| Metric | Value |
|---|---:|
| Groups analysed | 7 |
| Total spins analysed | 741 |
| Prediction signals generated | 195 |
| Spin attempts evaluated while signal was active | 539 |
| Successful predictions | 193 |
| Missed spin attempts | 346 |
| Prediction success rate per evaluated spin | 35.81% |
| Average spins until prediction hit | 2.79 |
| Average misses before hit | 1.79 |

**Longest observed delay before hit:** `16` missed spins

- Group: `recent_spin_1`
- Source: `recent_spin`
- Terminal: `9`
- Numbers: `[9, 12, 27, 36]`

## Prediction Delay Analysis

| Terminal | Numbers | Groups Seen | Avg Longest Delay | Avg Success Rate | Avg Edge <=8 |
|---:|---|---:|---:|---:|---:|
| 9 | `[9, 19, 29]` | 1 | 16.00 | 5.88% | -53.28% |
| 0 | `[0, 10, 20, 30]` | 6 | 7.00 | 31.69% | 19.04% |
| 1 | `[1, 11, 21, 31]` | 7 | 6.00 | 40.20% | 33.79% |
| 3 | `[3, 13, 23, 33]` | 3 | 6.00 | 25.18% | 2.38% |
| 4 | `[4, 14, 24, 34]` | 2 | 4.50 | 29.29% | 35.71% |
| 2 | `[2, 12, 22, 32]` | 7 | 4.00 | 37.65% | 35.71% |
| 5 | `[5, 15, 25, 35]` | 2 | 1.50 | 41.67% | 35.71% |

## Best Terminal Sets Across Groups

| Rank | Terminal | Numbers | Groups Seen | Avg Edge <=8 | Avg Success Rate | Avg Longest Delay | Confidence |
|---:|---:|---|---:|---:|---:|---:|---|
| 1 | 2 | `[2, 12, 22, 32]` | 7 | 35.71% | 37.65% | 4.00 | Low |
| 2 | 5 | `[5, 15, 25, 35]` | 2 | 35.71% | 41.67% | 1.50 | Very Low |
| 3 | 4 | `[4, 14, 24, 34]` | 2 | 35.71% | 29.29% | 4.50 | Very Low |
| 4 | 1 | `[1, 11, 21, 31]` | 7 | 33.79% | 40.20% | 6.00 | Low |
| 5 | 0 | `[0, 10, 20, 30]` | 6 | 19.04% | 31.69% | 7.00 | Low |
| 6 | 3 | `[3, 13, 23, 33]` | 3 | 2.38% | 25.18% | 6.00 | Very Low |
| 7 | 9 | `[9, 19, 29]` | 1 | -53.28% | 5.88% | 16.00 | Very Low |

## Risky Terminal Sets Across Groups

| Rank | Terminal | Numbers | Groups Seen | Avg Edge <=8 | Avg Success Rate | Avg Longest Delay | Confidence |
|---:|---:|---|---:|---:|---:|---:|---|
| 1 | 9 | `[9, 19, 29]` | 1 | -53.28% | 5.88% | 16.00 | Very Low |
| 2 | 3 | `[3, 13, 23, 33]` | 3 | 2.38% | 25.18% | 6.00 | Very Low |
| 3 | 0 | `[0, 10, 20, 30]` | 6 | 19.04% | 31.69% | 7.00 | Low |
| 4 | 1 | `[1, 11, 21, 31]` | 7 | 33.79% | 40.20% | 6.00 | Low |
| 5 | 4 | `[4, 14, 24, 34]` | 2 | 35.71% | 29.29% | 4.50 | Very Low |
| 6 | 2 | `[2, 12, 22, 32]` | 7 | 35.71% | 37.65% | 4.00 | Low |
| 7 | 5 | `[5, 15, 25, 35]` | 2 | 35.71% | 41.67% | 1.50 | Very Low |

## Group Summary

| Group | Source | Spins | Signals | Spin Attempts | Successes | Success Rate | Avg Misses Before Hit | Longest Delay | Best Terminal | Risky Terminal |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| recent_spin_1 | recent_spin | 71 | 15 | 55 | 15 | 27.27% | 2.67 | 16 | `2 [2, 12, 22, 32] Edge<=8=+35.71%` | `9 [9, 19, 29] Edge<=8=-53.28%` |
| recent_spin_2 | recent_spin | 64 | 14 | 49 | 14 | 28.57% | 2.50 | 13 | `2 [2, 12, 22, 32] Edge<=8=+35.71%` | `0 [0, 10, 20, 30] Edge<=8=-64.29%` |
| recent_spin_3 | recent_spin | 231 | 71 | 159 | 71 | 44.65% | 1.24 | 9 | `5 [5, 15, 25, 35] Edge<=8=+35.71%` | `1 [1, 11, 21, 31] Edge<=8=+32.26%` |
| recent_spin_5 | recent_spin | 109 | 26 | 82 | 26 | 31.71% | 2.15 | 13 | `0 [0, 10, 20, 30] Edge<=8=+35.71%` | `1 [1, 11, 21, 31] Edge<=8=+25.71%` |
| recent_spin_7 | recent_spin | 89 | 21 | 67 | 20 | 29.85% | 2.35 | 12 | `1 [1, 11, 21, 31] Edge<=8=+35.71%` | `3 [3, 13, 23, 33] Edge<=8=-64.29%` |
| recent_spin_9 | recent_spin | 156 | 43 | 112 | 43 | 38.39% | 1.60 | 6 | `5 [5, 15, 25, 35] Edge<=8=+35.71%` | `0 [0, 10, 20, 30] Edge<=8=+35.71%` |
| recent_spin_12 | recent_spin | 21 | 5 | 15 | 4 | 26.67% | 2.75 | 5 | `1 [1, 11, 21, 31] Edge<=8=+35.71%` | `2 [2, 12, 22, 32] Edge<=8=+35.71%` |

## Interpretation And Next Actions

### Focus Candidates

- Terminal `2` -> `[2, 12, 22, 32]`: average edge within 8 misses `35.71%`, seen in `7` groups, confidence `Low`.
- Terminal `5` -> `[5, 15, 25, 35]`: average edge within 8 misses `35.71%`, seen in `2` groups, confidence `Very Low`.
- Terminal `4` -> `[4, 14, 24, 34]`: average edge within 8 misses `35.71%`, seen in `2` groups, confidence `Very Low`.
- Terminal `1` -> `[1, 11, 21, 31]`: average edge within 8 misses `33.79%`, seen in `7` groups, confidence `Low`.
- Terminal `0` -> `[0, 10, 20, 30]`: average edge within 8 misses `19.04%`, seen in `6` groups, confidence `Low`.

### Avoid / Treat Carefully

- Terminal `9` -> `[9, 19, 29]`: average edge within 8 misses `-53.28%`, average longest delay `16.00`.
- Terminal `3` -> `[3, 13, 23, 33]`: average edge within 8 misses `2.38%`, average longest delay `6.00`.
- Terminal `0` -> `[0, 10, 20, 30]`: average edge within 8 misses `19.04%`, average longest delay `7.00`.
- Terminal `1` -> `[1, 11, 21, 31]`: average edge within 8 misses `33.79%`, average longest delay `6.00`.
- Terminal `4` -> `[4, 14, 24, 34]`: average edge within 8 misses `35.71%`, average longest delay `4.50`.

### Important Notes

- `Live analysis` includes non-backfill groups such as `recent_spin` and `auto roulette`.
- `Back-fill analysis` is separated because it may represent historical catch-up data.
- Do not mix live and back-fill performance when judging live behaviour.
- `Prediction signals generated` means new terminal selections created by the pattern.
- `Spin attempts evaluated` means spins checked while a prediction was active.
- Small groups and terminals seen only a few times should not be trusted independently.
