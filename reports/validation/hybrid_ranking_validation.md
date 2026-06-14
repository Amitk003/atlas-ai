# Hybrid Ranking Validation Report

## Executive Summary

- **Top 20 Overlap**: 6/20 candidates appear in both Atlas and Hybrid Top 20
- **Atlas-only in Top 20**: 14 candidates
- **Hybrid-only in Top 20**: 14 candidates
- **Mean Promotion Rank Change**: +709.5 positions
- **Mean Demotion Rank Change**: -699.7 positions

## 1. Top 20 Candidate Comparison

| Candidate | Atlas Rank | Hybrid Rank | Atlas Score | Sem Sim | Hybrid Score | Status |
|-----------|------------|-------------|-------------|---------|--------------|--------|
| CAND_0051486 | 492 | 1 | 52.25 | 100.00 | 66.57 | Hybrid Only |
| CAND_0081846 | 1 | 2 | 64.01 | 71.59 | 66.28 | Both |
| CAND_0011687 | 29 | 3 | 57.62 | 85.91 | 66.11 | Hybrid Only |
| CAND_0093547 | 12 | 4 | 58.61 | 82.07 | 65.65 | Both |
| CAND_0051004 | 143 | 5 | 54.72 | 91.03 | 65.61 | Hybrid Only |
| CAND_0068351 | 4 | 6 | 60.37 | 77.12 | 65.39 | Both |
| CAND_0079064 | 153 | 7 | 54.59 | 87.22 | 64.38 | Hybrid Only |
| CAND_0002025 | 3 | 8 | 60.76 | 72.74 | 64.35 | Both |
| CAND_0033861 | 35 | 9 | 57.29 | 80.42 | 64.23 | Hybrid Only |
| CAND_0062247 | 190 | 10 | 54.03 | 87.52 | 64.08 | Hybrid Only |
| CAND_0065878 | 13 | 11 | 58.55 | 76.89 | 64.06 | Both |
| CAND_0005269 | 37 | 12 | 57.10 | 77.85 | 63.32 | Hybrid Only |
| CAND_0046064 | 46 | 13 | 56.55 | 78.16 | 63.04 | Hybrid Only |
| CAND_0010541 | 515 | 14 | 52.16 | 88.19 | 62.97 | Hybrid Only |
| CAND_0093193 | 141 | 15 | 54.72 | 82.08 | 62.93 | Hybrid Only |
| CAND_0062413 | 341 | 16 | 53.03 | 85.23 | 62.69 | Hybrid Only |
| CAND_0065561 | 513 | 17 | 52.17 | 85.64 | 62.21 | Hybrid Only |
| CAND_0015581 | 42 | 18 | 56.76 | 74.88 | 62.20 | Hybrid Only |
| CAND_0077337 | 2 | 19 | 61.75 | 63.16 | 62.17 | Both |
| CAND_0017918 | 350 | 20 | 52.98 | 82.61 | 61.87 | Hybrid Only |
| CAND_0071974 | 9 | 22 | 59.45 | 66.18 | 61.47 | Atlas Only |
| CAND_0018499 | 5 | 26 | 60.08 | 62.94 | 60.94 | Atlas Only |
| CAND_0074735 | 14 | 48 | 58.54 | 62.53 | 59.73 | Atlas Only |
| CAND_0088025 | 17 | 54 | 58.23 | 60.93 | 59.04 | Atlas Only |
| CAND_0037980 | 6 | 83 | 59.93 | 52.06 | 57.57 | Atlas Only |
| CAND_0045064 | 7 | 101 | 59.88 | 49.18 | 56.67 | Atlas Only |
| CAND_0025175 | 15 | 121 | 58.35 | 49.03 | 55.55 | Atlas Only |
| CAND_0086022 | 16 | 126 | 58.29 | 48.55 | 55.37 | Atlas Only |
| CAND_0084524 | 18 | 176 | 58.22 | 44.50 | 54.10 | Atlas Only |
| CAND_0022260 | 11 | 200 | 58.72 | 41.52 | 53.56 | Atlas Only |
| CAND_0042285 | 8 | 230 | 59.69 | 36.46 | 52.72 | Atlas Only |
| CAND_0073874 | 10 | 294 | 59.29 | 33.26 | 51.48 | Atlas Only |
| CAND_0086540 | 19 | 361 | 58.08 | 32.10 | 50.29 | Atlas Only |
| CAND_0052141 | 20 | 577 | 58.08 | 20.62 | 46.84 | Atlas Only |

## 2. Promotion Audit (Top 50)

### Top 10 Promoted Candidates

| Candidate | Atlas Rank | Hybrid Rank | Change | Semantic Sim | Promotion Reason |
|-----------|------------|-------------|--------|--------------|------------------|
| CAND_0005538 | 996 | 23 | +973 | 86.5 | github_activity, strong_semantic_match, high_technical_score |
| CAND_0051692 | 981 | 68 | +913 | 76.1 | github_activity, strong_semantic_match, high_technical_score |
| CAND_0076412 | 940 | 52 | +888 | 79.2 | retrieval_skills, startup_experience, github_activity, strong_semantic_match, high_technical_score |
| CAND_0091899 | 908 | 44 | +864 | 81.3 | retrieval_skills, vector_db_skills, strong_semantic_match, high_technical_score |
| CAND_0070968 | 932 | 89 | +843 | 72.9 | startup_experience, high_technical_score |
| CAND_0028816 | 926 | 98 | +828 | 71.2 | retrieval_skills, vector_db_skills, llm_skills, high_technical_score |
| CAND_0005808 | 939 | 120 | +819 | 67.5 | retrieval_skills, vector_db_skills, github_activity, high_technical_score |
| CAND_0058287 | 959 | 147 | +812 | 64.7 | retrieval_skills, vector_db_skills, high_technical_score |
| CAND_0018961 | 854 | 51 | +803 | 78.8 | retrieval_skills, vector_db_skills, github_activity, strong_semantic_match, high_technical_score |
| CAND_0023396 | 964 | 161 | +803 | 63.5 | retrieval_skills, github_activity, high_technical_score |

### Promotion Reason Distribution

- **high_technical_score**: 50/50 candidates
- **retrieval_skills**: 45/50 candidates
- **vector_db_skills**: 34/50 candidates
- **llm_skills**: 29/50 candidates
- **github_activity**: 14/50 candidates
- **startup_experience**: 9/50 candidates
- **strong_semantic_match**: 8/50 candidates

## 3. Demotion Audit (Top 50)

### Top 10 Demoted Candidates

| Candidate | Atlas Rank | Hybrid Rank | Change | Semantic Sim | Demotion Cause |
|-----------|------------|-------------|--------|--------------|----------------|
| CAND_0065530 | 98 | 956 | -858 | 4.4 | low_semantic_match, low_github_activity |
| CAND_0038872 | 118 | 961 | -843 | 3.6 | low_semantic_match, low_github_activity |
| CAND_0031726 | 99 | 919 | -820 | 8.6 | low_semantic_match, low_github_activity |
| CAND_0033472 | 150 | 959 | -809 | 4.9 | low_semantic_match, low_github_activity |
| CAND_0064221 | 41 | 842 | -801 | 11.4 | low_semantic_match, low_github_activity |
| CAND_0017552 | 52 | 844 | -792 | 12.3 | low_semantic_match, low_github_activity |
| CAND_0096466 | 127 | 900 | -773 | 11.3 | low_semantic_match |
| CAND_0049836 | 32 | 799 | -767 | 12.3 | low_semantic_match, low_github_activity |
| CAND_0049237 | 96 | 862 | -766 | 13.5 | low_semantic_match, low_github_activity |
| CAND_0099661 | 79 | 841 | -762 | 14.0 | low_semantic_match, low_github_activity |

### Demotion Cause Distribution

- **low_semantic_match**: 50/50 candidates
- **low_github_activity**: 46/50 candidates

### Fairness Assessment

- **0/50** demoted candidates may have been unfairly penalized by semantic similarity
- **50/50** demoted candidates show legitimate skill/match gaps

## 4. Correlation Analysis

| Metric 1 | Metric 2 | Correlation |
|----------|----------|-------------|
| atlas_score | atlas_score | 1.0000 |
| atlas_score | semantic_similarity | 0.1644 |
| atlas_score | hybrid_score | 0.3868 |
| semantic_similarity | atlas_score | 0.1644 |
| semantic_similarity | semantic_similarity | 1.0000 |
| semantic_similarity | hybrid_score | 0.9732 |
| hybrid_score | atlas_score | 0.3868 |
| hybrid_score | semantic_similarity | 0.9732 |
| hybrid_score | hybrid_score | 1.0000 |

## 5. Weight Tuning Results

See `reports/hybrid_weight_tuning.md` for the full weight optimization analysis.

## 6. Conclusion

### Is Semantic Reranking Beneficial?

- With only 30% Top 20 overlap, semantic reranking significantly reshuffles the ranking. This may surface semantically strong candidates but risks introducing noise.

- **709.5** average rank improvement for promoted candidates
- **-699.7** average rank drop for demoted candidates

### Recommendations

1. Use hybrid scores as a secondary ranking signal alongside Atlas
2. For final candidate selection, consider both Atlas and Hybrid rankings
3. Candidates promoted by semantic similarity should be manually reviewed for skill depth
4. Candidates demoted primarily due to low semantic match should not be excluded — they may still be strong technically