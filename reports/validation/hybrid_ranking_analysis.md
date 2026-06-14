# Hybrid Ranking Analysis Report

**Job:** Senior AI Engineer — Founding Team at Redrob AI (Series A AI-native talent intelligence platform)
**Method:** 70% Atlas Score + 30% Semantic Similarity (bge-base-en-v1.5)
**Candidates analyzed:** 1,000

## Summary

- **Overlap between original and hybrid Top 100:** 28/100 (28.0%)
- **Promoted into Top 100:** 72
- **Demoted from Top 100:** 72

## Score Distributions (Hybrid Top 100)

- **atlas_score**: mean=54.3, std=2.8, min=50.5, max=64.0
- **semantic_similarity**: mean=73.0, std=7.8, min=52.1, max=100.0
- **hybrid_score**: mean=59.9, std=2.5, min=56.7, max=66.6

## Candidates Promoted into Top 100

These candidates were ranked below 100 by Atlas Score alone but moved up due to high semantic similarity with the JD.

| Candidate ID | Original Rank | Hybrid Rank | Atlas | Semantic | Hybrid | Reason |
|-------------|--------------|-------------|-------|----------|--------|--------|
| CAND_0051486 | 492 | 1 | 52.2 | 100.0 | 66.6 | High semantic match |
| CAND_0051004 | 143 | 5 | 54.7 | 91.0 | 65.6 | High semantic match |
| CAND_0079064 | 153 | 7 | 54.6 | 87.2 | 64.4 | High semantic match |
| CAND_0062247 | 190 | 10 | 54.0 | 87.5 | 64.1 | High semantic match |
| CAND_0010541 | 515 | 14 | 52.2 | 88.2 | 63.0 | High semantic match |
| CAND_0093193 | 141 | 15 | 54.7 | 82.1 | 62.9 | High semantic match |
| CAND_0062413 | 341 | 16 | 53.0 | 85.2 | 62.7 | High semantic match |
| CAND_0065561 | 513 | 17 | 52.2 | 85.6 | 62.2 | High semantic match |
| CAND_0017918 | 350 | 20 | 53.0 | 82.6 | 61.9 | High semantic match |
| CAND_0062707 | 147 | 21 | 54.7 | 78.4 | 61.8 | High semantic match |
| CAND_0005538 | 996 | 23 | 50.5 | 86.5 | 61.3 | High semantic match |
| CAND_0052682 | 519 | 25 | 52.1 | 82.0 | 61.1 | High semantic match |
| CAND_0058412 | 673 | 27 | 51.5 | 82.8 | 60.9 | High semantic match |
| CAND_0077498 | 343 | 28 | 53.0 | 79.0 | 60.8 | High semantic match |
| CAND_0002344 | 229 | 29 | 53.7 | 77.4 | 60.8 | High semantic match |
| CAND_0088526 | 217 | 30 | 53.8 | 76.7 | 60.7 | High semantic match |
| CAND_0006567 | 283 | 31 | 53.4 | 77.6 | 60.6 | High semantic match |
| CAND_0027723 | 496 | 32 | 52.2 | 80.0 | 60.6 | High semantic match |
| CAND_0021491 | 573 | 35 | 51.9 | 80.5 | 60.5 | High semantic match |
| CAND_0098952 | 783 | 36 | 51.1 | 82.2 | 60.4 | High semantic match |

## Candidates Demoted from Top 100

These candidates were in the Top 100 by Atlas Score but dropped due to lower semantic similarity.

| Candidate ID | Original Rank | Hybrid Rank | Atlas | Semantic | Hybrid | Reason |
|-------------|--------------|-------------|-------|----------|--------|--------|
| CAND_0045064 | 7 | 101 | 59.9 | 49.2 | 56.7 | Moderate semantic penalty |
| CAND_0042285 | 8 | 230 | 59.7 | 36.5 | 52.7 | Low semantic match |
| CAND_0073874 | 10 | 294 | 59.3 | 33.3 | 51.5 | Low semantic match |
| CAND_0022260 | 11 | 200 | 58.7 | 41.5 | 53.6 | Moderate semantic penalty |
| CAND_0025175 | 15 | 121 | 58.3 | 49.0 | 55.6 | Moderate semantic penalty |
| CAND_0086022 | 16 | 126 | 58.3 | 48.6 | 55.4 | Moderate semantic penalty |
| CAND_0084524 | 18 | 176 | 58.2 | 44.5 | 54.1 | Moderate semantic penalty |
| CAND_0086540 | 19 | 361 | 58.1 | 32.1 | 50.3 | Low semantic match |
| CAND_0052141 | 20 | 577 | 58.1 | 20.6 | 46.8 | Low semantic match |
| CAND_0088960 | 22 | 114 | 58.0 | 51.2 | 56.0 | Moderate semantic penalty |
| CAND_0022615 | 26 | 154 | 57.8 | 47.6 | 54.7 | Moderate semantic penalty |
| CAND_0090977 | 27 | 134 | 57.6 | 49.4 | 55.2 | Moderate semantic penalty |
| CAND_0012918 | 30 | 790 | 57.6 | 12.3 | 44.0 | Low semantic match |
| CAND_0074824 | 31 | 491 | 57.5 | 25.8 | 48.0 | Low semantic match |
| CAND_0049836 | 32 | 799 | 57.5 | 12.3 | 43.9 | Low semantic match |
| CAND_0029730 | 33 | 118 | 57.4 | 51.9 | 55.7 | Moderate semantic penalty |
| CAND_0052486 | 34 | 131 | 57.3 | 50.4 | 55.3 | Moderate semantic penalty |
| CAND_0039982 | 36 | 344 | 57.2 | 35.4 | 50.7 | Low semantic match |
| CAND_0044855 | 39 | 116 | 57.0 | 53.0 | 55.8 | Moderate semantic penalty |
| CAND_0001921 | 40 | 217 | 56.8 | 44.3 | 53.0 | Moderate semantic penalty |

## Key Insights

- Promoted candidates have avg semantic similarity of **74.3** (vs threshold)
- Demoted candidates have avg semantic similarity of **36.9**
- Semantic reranking promotes candidates whose **experience and skills align more closely** with the JD's specific requirements, even if their keyword-based scores are lower.
- This catches candidates who may not use the exact same terminology as the JD but have equivalent or relevant experience (e.g., 'recommendation systems' vs 'ranking').