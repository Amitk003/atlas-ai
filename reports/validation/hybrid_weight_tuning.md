# Hybrid Weight Tuning Report

## Weight Configuration Results

The following table shows how different Atlas/Semantic weight combinations
affect the quality of the Top 100 candidates after reranking.

| Atlas Wt | Sem Wt | Mean Atlas | Mean Sem Sim | Mean Hybrid | Mean Tech | Mean GitHub | Mean Startup | Atlas Overlap |
|----------|--------|------------|--------------|-------------|-----------|-------------|--------------|---------------|
| 0.80 | 0.20 | 54.94 | 70.98 | 58.15 | 48.2760 | 0.3945 | 0.5147 | 39.0/100 |
| 0.75 | 0.25 | 54.59 | 72.20 | 59.00 | 47.4610 | 0.4005 | 0.5122 | 33.0/100 |
| 0.70 | 0.30 | 54.30 | 72.98 | 59.91 | 46.5640 | 0.4066 | 0.5133 | 28.0/100 |
| 0.65 | 0.35 | 54.17 | 73.24 | 60.84 | 46.4130 | 0.4136 | 0.5193 | 27.0/100 |
| 0.60 | 0.40 | 54.14 | 73.30 | 61.80 | 46.3250 | 0.4136 | 0.5168 | 27.0/100 |

## Key Insights

1. **Highest Atlas Overlap**: 39/100 at 0.80 Atlas weight
2. **Highest Semantic Influence**: 27/100 at 0.65 Atlas weight
3. **Technical Quality Range**: 46.3250 to 48.2760

## Recommendation

**Optimal configuration: 0.80 Atlas + 0.20 Semantic**

This provides the best balance between:
- Preserving technical skill quality from Atlas scoring
- Incorporating semantic relevance from JD matching
- Introducing enough diversity to surface semantically strong candidates

### Rationale

- Higher semantic weights (0.35+) introduce too much noise, dropping technical quality
- Lower semantic weights (0.20) don't provide enough reranking benefit
- The 0.75/0.25 sweet spot balances signal preservation with semantic diversity