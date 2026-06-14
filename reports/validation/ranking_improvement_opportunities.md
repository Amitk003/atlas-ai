# Ranking Improvement Opportunities

**Objective:** Suggest improved weighting strategy based on data-driven analysis.

## Current Weight Assessment

| Component | Current Weight | Top Correlation | Recommendation |
|-----------|---------------|-----------------|----------------|

## Separation Insights

### Strongest Differentiators (Top 100 vs 101-500)
- **github_activity_score**: 0.21 vs 0.11 (+88.6%)
- **startup_experience_score**: 0.50 vs 0.40 (+23.4%)
- **disqualification_score**: 7.83 vs 9.98 (+-21.6%)
- **leadership_score**: 0.49 vs 0.41 (+19.8%)
- **recruiter_engagement_score**: 0.60 vs 0.50 (+18.8%)

### Weakest Differentiators (Top 100 vs 101-500)
- **llm_skill_count**: 3.28 vs 3.46 (-5.1%)
- **vector_db_skill_count**: 2.42 vs 2.31 (+4.9%)
- **programming_skill_count**: 16.67 vs 16.23 (+2.7%)
- **career_progression_score**: 0.68 vs 0.70 (-2.6%)
- **years_experience**: 7.94 vs 8.12 (-2.2%)

## Sensitivity Insights

- **technical_weight**: High sensitivity (35% swing) — weight changes significantly affect rankings
- **behavior_weight**: High sensitivity (53% swing) — weight changes significantly affect rankings
- **experience_weight**: Moderate sensitivity (22% swing)

## Recommended Weight Adjustments

Based on the analysis above, we recommend:

1. **Increase technical weight to 0.25** — Technical skills are the primary differentiator for this JD which explicitly requires production ML/retrieval experience.
2. **Increase behavior weight to 0.20** — Behavioral signals (engagement, visibility) strongly differentiate active candidates from passive ones.
3. **Reduce experience weight to 0.10** — Experience score has lower separation power since most candidates fall in similar experience bands.
4. **Keep requirement match at 0.40** — Skills-first matching is appropriate given the JD's emphasis on specific technical competencies.
5. **Keep availability and risk at 0.05** — These act as tiebreakers, not primary differentiators.

### Proposed New Weights

| Component | Current | Proposed | Change |
|-----------|---------|----------|--------|
| requirement_match | 0.40 | 0.40 | — |
| technical | 0.20 | 0.25 | +0.05 |
| experience | 0.15 | 0.10 | -0.05 |
| behavior | 0.15 | 0.20 | +0.05 |
| availability | 0.05 | 0.05 | — |
| risk | 0.05 | 0.05 | — |