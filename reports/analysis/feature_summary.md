# Atlas AI - Feature Summary Report

Generated: 2026-06-14 14:58:08

---

## 1. Dataset Overview

- **Total candidates:** 100,051
- **Total features:** 29
- **Candidate ID column:** candidate_id

## 2. Feature Categories

### Technical Features

- **ai_skill_count:** mean=0.85, std=1.27, max=11
- **retrieval_skill_count:** mean=0.37, std=1.04, max=7
- **llm_skill_count:** mean=0.27, std=0.85, max=5
- **vector_db_skill_count:** mean=0.21, std=0.59, max=5
- **ranking_skill_count:** mean=0.08, std=0.28, max=3
- **search_skill_count:** mean=0.08, std=0.28, max=3
- **programming_skill_count:** mean=6.05, std=3.55, max=27

### Experience Features

- **years_experience:** mean=7.17, std=3.82
- **seniority_score:** mean=0.54, std=0.07
- **leadership_score:** mean=0.17, std=0.22
- **career_progression_score:** mean=0.70, std=0.23
- **startup_experience_score:** mean=0.15, std=0.24

### Behavior Features

- **github_activity_score:** mean=0.10, std=0.17
- **recruiter_engagement_score:** mean=0.49, std=0.20
- **profile_visibility_score:** mean=0.58, std=0.16
- **interview_success_score:** mean=0.62, std=0.17
- **responsiveness_score:** mean=0.41, std=0.18

### Availability Features

- **notice_period_score:** mean=87.38, std=36.59
- **recent_activity_score:** mean=1.00, std=0.00
- **open_to_work:** mean=0.35, std=0.48

### Risk Features

- **duplicate_penalty:** mean=0.00, std=0.02
- **anomaly_penalty:** mean=0.00, std=0.00
- **timeline_consistency_score:** mean=0.70, std=0.00

## 3. Composite Scores

- **technical_score:** mean=9.5, std=10.8, min=0.0, max=67.4
- **experience_score:** mean=45.9, std=12.6, min=17.0, max=79.2
- **behavior_score:** mean=42.3, std=8.6, min=7.5, max=78.0
- **availability_score:** mean=57.8, std=17.6, min=35.0, max=100.0
- **risk_score:** mean=88.0, std=0.5, min=73.0, max=88.0

## 4. Top Behavioral Signals

| Rank | Signal | Quality | Richness | Uniqueness | Composite |
|------|--------|---------|----------|------------|-----------|
| 1 | redrob_signals.connection_count | 100.0 | 40.4 | 1.2 | 51.4 |
| 2 | redrob_signals.verified_phone | 100.0 | 30.0 | 0.0 | 47.0 |
| 3 | redrob_signals.linkedin_connected | 100.0 | 29.5 | 0.0 | 46.8 |
| 4 | redrob_signals.open_to_work_flag | 100.0 | 29.3 | 0.0 | 46.7 |
| 5 | redrob_signals.willing_to_relocate | 100.0 | 27.1 | 0.0 | 45.8 |
| 6 | redrob_signals.verified_email | 100.0 | 26.7 | 0.0 | 45.7 |
| 7 | redrob_signals.search_appearance_30d | 100.0 | 8.2 | 0.8 | 38.5 |
| 8 | redrob_signals.avg_response_time_hours | 100.0 | 6.1 | 2.8 | 38.1 |
| 9 | redrob_signals.notice_period_days | 100.0 | 1.2 | 0.0 | 35.5 |
| 10 | redrob_signals.profile_views_received_30 | 100.0 | 1.0 | 0.3 | 35.5 |
| 11 | redrob_signals.github_activity_score | 100.0 | 0.5 | 0.8 | 35.4 |
| 12 | redrob_signals.profile_completeness_scor | 100.0 | 0.5 | 0.7 | 35.4 |
| 13 | redrob_signals.expected_salary_range_inr | 100.0 | 0.2 | 0.6 | 35.2 |
| 14 | redrob_signals.endorsements_received | 100.0 | 0.4 | 0.2 | 35.2 |
| 15 | redrob_signals.expected_salary_range_inr | 100.0 | 0.1 | 0.4 | 35.2 |
| 16 | profile.years_of_experience | 100.0 | 0.1 | 0.1 | 35.1 |
| 17 | redrob_signals.saved_by_recruiters_30d | 100.0 | 0.1 | 0.1 | 35.0 |
| 18 | redrob_signals.recruiter_response_rate | 100.0 | 0.0 | 0.1 | 35.0 |
| 19 | redrob_signals.offer_acceptance_rate | 100.0 | 0.0 | 0.1 | 35.0 |
| 20 | redrob_signals.interview_completion_rate | 100.0 | 0.0 | 0.1 | 35.0 |

## 5. Feature Distributions

### Numeric Features

- **ai_skill_count:** mean=0.850, std=1.272, min=0.000, max=11.000
- **retrieval_skill_count:** mean=0.372, std=1.040, min=0.000, max=7.000
- **llm_skill_count:** mean=0.265, std=0.849, min=0.000, max=5.000
- **vector_db_skill_count:** mean=0.207, std=0.592, min=0.000, max=5.000
- **ranking_skill_count:** mean=0.079, std=0.278, min=0.000, max=3.000
- **search_skill_count:** mean=0.077, std=0.277, min=0.000, max=3.000
- **programming_skill_count:** mean=6.054, std=3.552, min=0.000, max=27.000
- **years_experience:** mean=7.166, std=3.825, min=0.000, max=16.900
- **seniority_score:** mean=0.538, std=0.069, min=0.200, max=0.850
- **leadership_score:** mean=0.167, std=0.221, min=0.000, max=0.550
- **career_progression_score:** mean=0.695, std=0.227, min=0.300, max=1.000
- **startup_experience_score:** mean=0.153, std=0.242, min=0.000, max=1.000
- **github_activity_score:** mean=0.103, std=0.174, min=0.000, max=0.969
- **recruiter_engagement_score:** mean=0.487, std=0.195, min=0.000, max=1.000
- **profile_visibility_score:** mean=0.584, std=0.159, min=0.000, max=0.998
- **interview_success_score:** mean=0.619, std=0.171, min=0.300, max=1.000
- **responsiveness_score:** mean=0.413, std=0.184, min=0.000, max=0.959
- **notice_period_score:** mean=87.381, std=36.590, min=0.000, max=150.000
- **recent_activity_score:** mean=1.000, std=0.000, min=1.000, max=1.000
- **open_to_work:** mean=0.353, std=0.478, min=0.000, max=1.000
- **duplicate_penalty:** mean=0.000, std=0.016, min=0.000, max=0.500
- **anomaly_penalty:** mean=0.000, std=0.000, min=0.000, max=0.000
- **timeline_consistency_score:** mean=0.700, std=0.000, min=0.700, max=0.700
- **technical_score:** mean=9.505, std=10.753, min=0.000, max=67.400
- **experience_score:** mean=45.895, std=12.597, min=17.000, max=79.250
- **behavior_score:** mean=42.299, std=8.639, min=7.500, max=77.970
- **availability_score:** mean=57.764, std=17.621, min=35.000, max=100.000
- **risk_score:** mean=87.985, std=0.474, min=73.000, max=88.000

---

*Report generated by Atlas AI Candidate Intelligence Engine*
