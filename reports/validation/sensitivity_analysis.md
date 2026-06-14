# Sensitivity Analysis Report

**Objective:** Measure how ranking changes when Atlas Score weights are adjusted.

## Methodology

For each parameter, we vary the weight while keeping other weights proportional.
We measure the overlap between the original Top 100 and the new Top 100 after re-ranking.


## Technical Weight

| Value | Top 100 Overlap | Overlap % | Mean Atlas | Std Atlas |
|-------|-----------------|-----------|------------|-----------|
| 0.10 | 80/100 | 80% | 36.7 | 4.8 |
| 0.15 | 89/100 | 89% | 35.6 | 4.9 |
| 0.20 (base) | 100/100 | 100% | 34.6 | 5.0 |
| 0.25 | 89/100 | 89% | 33.5 | 5.1 |
| 0.30 | 82/100 | 82% | 32.5 | 5.3 |
| 0.35 | 71/100 | 71% | 31.4 | 5.5 |
| 0.40 | 65/100 | 65% | 30.4 | 5.7 |

## Behavior Weight

| Value | Top 100 Overlap | Overlap % | Mean Atlas | Std Atlas |
|-------|-----------------|-----------|------------|-----------|
| 0.05 | 79/100 | 79% | 33.4 | 5.3 |
| 0.10 | 85/100 | 85% | 34.0 | 5.1 |
| 0.15 (base) | 100/100 | 100% | 34.6 | 5.0 |
| 0.20 | 86/100 | 86% | 35.2 | 4.8 |
| 0.25 | 64/100 | 64% | 35.8 | 4.8 |
| 0.30 | 47/100 | 47% | 36.4 | 4.8 |

## Experience Weight

| Value | Top 100 Overlap | Overlap % | Mean Atlas | Std Atlas |
|-------|-----------------|-----------|------------|-----------|
| 0.05 | 78/100 | 78% | 33.0 | 5.0 |
| 0.10 | 92/100 | 92% | 33.8 | 5.0 |
| 0.15 (base) | 100/100 | 100% | 34.6 | 5.0 |
| 0.20 | 93/100 | 93% | 35.4 | 5.0 |
| 0.25 | 88/100 | 88% | 36.1 | 5.2 |
| 0.30 | 79/100 | 79% | 36.9 | 5.4 |

## Key Findings

- **technical_weight**: Overlap ranges from 65% to 100% (stability range: 35%)
- **behavior_weight**: Overlap ranges from 47% to 100% (stability range: 53%)
- **experience_weight**: Overlap ranges from 78% to 100% (stability range: 22%)