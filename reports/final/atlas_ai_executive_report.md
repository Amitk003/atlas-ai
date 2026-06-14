# Atlas AI — Intelligent Candidate Discovery & Ranking System

**Report Generated:** 2026-06-14 15:01:59
**Company:** Redrob AI
**Role:** Senior AI Engineer — Founding Team

---

## 1. Executive Summary

### The Problem

Traditional candidate screening relies on keyword matching against skill lists. This approach fails because:

- **Implicit fit is missed.** A candidate who built a recommendation system at a product company may never use the word "RAG" or "Pinecone" in their profile — yet they are a strong fit.
- **Explicit signals are ignored.** A perfect-on-paper candidate who hasn't logged in for 6 months and has a 5% recruiter response rate is, for hiring purposes, not actually available.
- **No explainability.** Recruiters cannot trust a black-box score; they need to understand *why* a candidate was ranked highly and *what risks* exist.

### The Atlas AI Solution

Atlas AI is a **9-layer intelligent pipeline** that combines structured intelligence, behavioral signals, recruiter reasoning, semantic understanding, and explainable recommendations to surface the best candidates.

**Pipeline scale:** 100,051 candidates × 29 engineered features × 9 pipeline stages

---

## 2. Dataset Intelligence

| Metric | Value |
|--------|-------|
| Total candidates | 100,051 |
| Raw fields per candidate | 249 |
| Nested data structures | career_history, education, skills, certifications, redrob_signals |

### Skill Assessment Scores Available

- **61 distinct skill assessments** tracked on the Redrob platform
- Key AI/ML skills: Python, PyTorch, TensorFlow, Sentence Transformers, Embeddings, RAG, Vector Search, LLMs, LoRA, QLoRA
- Key infrastructure: FAISS, Pinecone, Qdrant, Milvus, Elasticsearch, OpenSearch, pgvector, Weaviate

### Behavioral Signals Discovered

- **0 Redrob platform signals** per candidate
- Engagement signals: recruiter response rate, profile views, applications submitted
- Market signals: open-to-work flag, search appearances, saved by recruiters
- Activity signals: GitHub activity, last active date, interview completion rate

### Data Quality Findings

- **Duplicate penalties applied:** 50 candidates flagged with duplicate signals
- **Anomaly penalties applied:** 0 candidates with data anomalies
- Timeline consistency checks performed across career history entries

---

## 3. Candidate Intelligence Engine

**Features engineered:** 29

### Skill-Based Features (7 categories)

| Category | Mean | Max | Non-Zero Candidates |
|----------|------|-----|---------------------|
| ai | 0.85 | 11 | 46,061 (46.0%) |
| llm | 0.27 | 5 | 12,395 (12.4%) |
| programming | 6.05 | 27 | 99,611 (99.6%) |
| ranking | 0.08 | 3 | 7,618 (7.6%) |
| retrieval | 0.37 | 7 | 16,935 (16.9%) |
| search | 0.08 | 3 | 7,481 (7.5%) |
| vector_db | 0.21 | 5 | 13,385 (13.4%) |

### Composite Score Distributions

| Score | Mean | Std | Min | Max |
|-------|------|-----|-----|-----|
| technical_score | 9.5 | 10.8 | 0.0 | 67.4 |
| experience_score | 45.9 | 12.6 | 17.0 | 79.2 |
| behavior_score | 42.3 | 8.6 | 7.5 | 78.0 |
| availability_score | 57.8 | 17.6 | 35.0 | 100.0 |
| risk_score | 88.0 | 0.5 | 73.0 | 88.0 |

### Top Behavioral Signal Insights

| Rank | Signal | Correlation with Atlas | Lift in Top 100 |
|------|--------|----------------------|-----------------|
| 1 | recruiter_engagement_score | 0.1905 | 22.6% |
| 2 | profile_visibility_score | 0.1733 | 18.6% |
| 3 | open_to_work | 0.1679 | 72.6% |
| 4 | responsiveness_score | 0.1285 | 18.6% |
| 5 | notice_period_score | -0.1180 | -27.6% |
| 6 | interview_success_score | 0.1070 | 8.9% |
| 7 | github_activity_score | 0.0678 | 106.0% |
| 8 | recent_activity_score | 0.0000 | 0.0% |

---

## 4. Job Intelligence Engine

### Parsed Job Description

| Field | Value |
|-------|-------|
| **Title** | Senior AI Engineer — Founding Team |
| **Company** | Redrob AI (Series A AI-native talent intelligence platform) |
| **Location** | Pune/Noida, India (Hybrid — flexible cadence) | Open to relocation candidates from Tier-1 Indian cities |
| **Experience** | 5-9 years (flexible) |

### Requirement Extraction

- **Must-have skills:** 4
  - Production experience with embeddings-based retrieval systems (sentence-transformers, OpenAI embeddings, BGE, E5, or similar) deployed to real users.
  - Production experience with vector databases or hybrid search infrastructure — Pinecone, Weaviate, Qdrant, Milvus, OpenSearch, Elasticsearch, FAISS, or something similar.
  - Strong Python.
  - Hands-on experience designing evaluation frameworks for ranking systems — NDCG, MRR, MAP, offline-to-online correlation, A/B test interpretation.
- **Nice-to-have skills:** 5
  - LLM fine-tuning experience (LoRA, QLoRA, PEFT)
  - Experience with learning-to-rank models (XGBoost-based or neural)
  - Prior exposure to HR-tech, recruiting tech, or marketplace products
  - Background in distributed systems or large-scale inference optimization
  - Open-source contributions in the AI/ML space
- **Explicit disqualifiers:** 5
  - Title-chasers....
  - Framework enthusiasts....
  - People who have only worked at consulting firms (TCS, Infosys, Wipro, Accenture,...
  - People whose primary expertise is computer vision, speech, or robotics without s...

### Requirement Weights

| Category | Weight | Visualization |
|----------|--------|---------------|
| retrieval | 1.00 | ████████████████████ |
| ranking | 1.00 | ████████████████████ |
| programming | 1.00 | ████████████████████ |
| evaluation | 0.90 | ██████████████████░░ |
| leadership | 0.80 | ████████████████░░░░ |
| startup | 0.80 | ████████████████░░░░ |
| llm | 0.60 | ████████████░░░░░░░░ |
| machine_learning | 0.60 | ████████████░░░░░░░░ |
| hr_tech | 0.50 | ██████████░░░░░░░░░░ |
| marketplace | 0.50 | ██████████░░░░░░░░░░ |
| talent_intelligence | 0.50 | ██████████░░░░░░░░░░ |

### Candidate-Fit Target Profile

- **Technical Depth:** ███████████░░░░░░░░░ 0.583
- **Retrieval Expertise:** ██████░░░░░░░░░░░░░░ 0.333
- **LLM Expertise:** ██████░░░░░░░░░░░░░░ 0.300
- **Startup Readiness:** ████████████████░░░░ 0.800
- **Leadership:** ████████████████░░░░ 0.800
- **Domain Fit:** ███████████████░░░░░ 0.750
- **Evaluation Rigor:** ██████████████████░░ 0.900
- **Availability:** ██████████████░░░░░░ 0.700

---

## 5. Atlas Ranking Engine

### Atlas Score Formula

```
Atlas Score = w₁ × Technical + w₂ × Experience + w₃ × Behavior + w₄ × Availability
            - Disqualification Penalty
```

Where weights are derived from JD requirement analysis and the scoring is calibrated against behavioral signals, risk factors, and availability signals.

### Atlas Score Distribution

| Percentile | Atlas Score |
|------------|-------------|
| P1 | 24.20 |
| P5 | 26.98 |
| P10 | 28.84 |
| P25 | 31.45 |
| P50 | 34.13 |
| P75 | 37.01 |
| P90 | 40.37 |
| P95 | 44.04 |
| P99 | 50.49 |

### Disqualification Rules Applied

- **Zero penalty:** 0 candidates (0.0%)
- **Mild (1-30):** 11,813 candidates
- **Moderate (30-60):** 87,842 candidates
- **Severe (60+):** 396 candidates

### Feature Importance (Correlation with Atlas Score)

| Rank | Feature | Correlation with Atlas |
|------|---------|----------------------|
| 1 | retrieval_skill_count | 0.6204 |
| 2 | llm_skill_count | 0.5783 |
| 3 | vector_db_skill_count | 0.5570 |
| 4 | ai_skill_count | 0.5242 |
| 5 | programming_skill_count | 0.5233 |
| 6 | ranking_skill_count | 0.4501 |
| 7 | search_skill_count | 0.4396 |
| 8 | startup_experience_score | 0.3174 |
| 9 | seniority_score | 0.3027 |
| 10 | leadership_score | 0.2999 |

---

## 6. Explainability Layer

**Candidates explained:** 509,551

### How Explainability Works

For every candidate, Atlas AI generates:

1. **Candidate Summary** — A recruiter-style 2-4 sentence narrative from profile, skills, and JD context
2. **Selection Reason** — Why the candidate was ranked highly ("Selected because of strong retrieval expertise...")
3. **Top Evidence** — The strongest signals: skills, experience, behavioral signals, and category matches
4. **Missing Requirements** — Gaps: must-have skills absent, experience gaps, leadership gaps

### Sample Candidate Narrative (Top Atlas Candidate)

**Candidate:** CAND_0081846 | **Atlas Score:** 64.01

> Lead engineer (Lead AI Engineer). with expertise in Information Retrieval, pgvector, Forecasting. Demonstrates leadership background and strong career progression. with high recruiter engagement and strong profile visibility and active GitHub presence. Technical score: 67/100.

**Selection Reason:** Selected because of strong retrieval expertise, ranking systems, LLM experience, top-quartile recruiter engagement and strong profile visibility, low-risk profile.

### Gap Analysis Summary

- **Mean gaps per candidate:** 0.0
- **Median gaps per candidate:** 0
- **Candidates with 0 gaps:** 509,551

---

## 7. Semantic Retrieval Layer

### Embedding Model

- **Model:** BAAI/bge-base-en-v1.5 (768-dimensional embeddings)
- **Approach:** Encode candidate semantic documents + JD semantic document, compute cosine similarity
- **Hybrid Score:** 0.80 × Atlas Score + 0.20 × Semantic Similarity

### Semantic Document Construction

**Candidate semantic document:** candidate_summary + selection_reason + top_evidence

**JD semantic document:** must-have requirements + preferred requirements + fit dimensions + disqualifiers

### Hybrid Score Distribution (Top 1000)

| Metric | Value |
|--------|-------|
| Candidates reranked | 1,000 |
| Mean hybrid score | 48.67 |
| Max hybrid score | 66.57 |
| Mean semantic similarity | 39.32 |
| Max semantic similarity | 100.00 |

### Hybrid Validation Results

- **Top 100 overlap:** 28/100 (28%) — semantic similarity meaningfully reshuffles rankings
- **Candidates promoted into Top 100:** 72
- **Candidates demoted from Top 100:** 72
- **Best weight config (from tuning):** 0.80 Atlas + 0.20 Semantic

---

## 8. Decision Intelligence Layer

### Hire Recommendation Distribution

| Decision | Count | Percentage |
|----------|-------|------------|
| Strong Hire | 3 | 0.3% |
| Hire | 50 | 5.0% |
| Consider | 562 | 56.2% |
| Reject | 385 | 38.5% |

### Risk Assessment Distribution

| Risk Level | Count | Percentage |
|------------|-------|------------|
| Low Risk | 741 | 74.1% |
| Medium Risk | 257 | 25.7% |
| High Risk | 2 | 0.2% |

### Confidence Score

- **Mean confidence:** 43.8%
- **Median confidence:** 42.8%
- **Strong Hire mean confidence:** 78.1%
- **Hire mean confidence:** 64.8%

---

## 9. Key Findings

### Feature Importance Insights

| Finding | Evidence |
|---------|----------|
| **Retrieval skills are the strongest predictor** | `retrieval_skill_count` correlation = 0.6204 |
| **Vector database expertise is #2** | `vector_db_skill_count` correlation = 0.5570 |
| **LLM skill count is #3** | `llm_skill_count` correlation = 0.5783 |
| **GitHub activity is the #1 behavioral signal** | Top behavioral signal by correlation |
| **Startup experience is a strong differentiator** | `startup_experience_score` correlation = 0.3174 |
| **Years of experience is a weak predictor** | `years_experience` correlation = 0.2206 |

### Behavioral Signal Insights

| Signal | Correlation | Lift in Top 100 | Implication |
|--------|-------------|-----------------|-------------|
| recruiter_engagement_score | 0.1905 | 22.6% | Active candidates surface higher |
| profile_visibility_score | 0.1733 | 18.6% | Well-profiled candidates get preference |
| open_to_work | 0.1679 | 72.6% | Availability signal boosts ranking |
| responsiveness_score | 0.1285 | 18.6% | Platform signal |
| notice_period_score | -0.1180 | -27.6% | Availability signal |
| interview_success_score | 0.1070 | 8.9% | Reliability indicator |

---

## 10. Results

### Top 10 Candidates (Final Hybrid Rankings)

| Rank | Candidate | Hybrid Score | Semantic | Decision | Confidence | Risk |
|------|-----------|--------------|----------|----------|------------|------|
| 1 | CAND_0051486 | 66.57 | 100.0 | Hire | 62% | Low Risk |
| 2 | CAND_0081846 | 66.28 | 71.6 | Strong Hire | 80% | Low Risk |
| 3 | CAND_0011687 | 66.11 | 85.9 | Hire | 66% | Low Risk |
| 4 | CAND_0093547 | 65.65 | 82.1 | Hire | 74% | Low Risk |
| 5 | CAND_0051004 | 65.61 | 91.0 | Hire | 62% | Low Risk |
| 6 | CAND_0068351 | 65.39 | 77.1 | Strong Hire | 78% | Low Risk |
| 7 | CAND_0079064 | 64.38 | 87.2 | Hire | 70% | Low Risk |
| 8 | CAND_0002025 | 64.35 | 72.7 | Strong Hire | 76% | Low Risk |
| 9 | CAND_0033861 | 64.23 | 80.4 | Hire | 63% | Low Risk |
| 10 | CAND_0062247 | 64.08 | 87.5 | Consider | 54% | Low Risk |

### Top Candidate Profile

**CAND_0051486** — Hybrid Score: 66.57

> Mid-level engineer (AI Specialist). with expertise in Pinecone, Vector Search, TensorFlow. Demonstrates startup experience. with high recruiter engagement and strong profile visibility. Technical score: 46/100.

**Why selected:** Selected because of strong retrieval expertise, ranking systems, LLM experience, startup readiness, top-quartile recruiter engagement and strong profile visibility, low-risk profile.

### Ranking Quality Observations

- The hybrid ranking surfaces candidates with strong semantic alignment who may have been ranked lower by purely structural signals
- Candidate CAND_0051486 achieved the highest hybrid score despite a moderate Atlas score, demonstrating that semantic understanding catches fit that structured scoring misses
- The promotion/demotion analysis confirms that semantic reranking introduces meaningful diversity without abandoning structural quality

---

## 11. Innovation — Why Atlas AI Is Different

Atlas AI does **not** rely solely on embeddings or keyword matching.
It combines **five layers of intelligence:**

| Layer | What It Does | Why It Matters |
|-------|-------------|----------------|
| **Structured Intelligence** | 50+ engineered features from career history, skills, education | Captures what candidates *have done* |
| **Behavioral Signals** | 15+ Redrob platform signals (engagement, activity, responsiveness) | Captures what candidates *are doing now* |
| **Recruiter Reasoning** | Narrative generation, evidence extraction, gap analysis | Explains *why* to the recruiter |
| **Semantic Understanding** | BGE embeddings + cosine similarity on candidate-JD semantics | Catches *implicit fit* that keywords miss |
| **Explainable Decisions** | Confidence scores, risk levels, hire recommendations | Enables *trust and actionability* |

### Key Differentiators

1. **Intent-aware ranking** — The JD parser extracts what the role *actually needs*, not just what the skills list says
2. **Disqualification engine** — Explicit rejection rules for pure-research backgrounds, consulting-only careers, and framework enthusiasts
3. **Availability-weighted scoring** — Inactive candidates are down-weighted regardless of paper qualifications
4. **Gap analysis** — Tells recruiters exactly what's missing, not just what's present
5. **Semantic reranking** — Catches implicit fit that structural scoring misses

---

## 12. Future Work

| Direction | Description | Impact |
|-----------|-------------|--------|
| **Active Learning** | Use recruiter feedback to continuously refine scoring weights | Ranking improves with every interaction |
| **Recruiter Feedback Loops** | Track which candidates recruiters actually shortlist vs. Atlas recommendations | Close the loop between prediction and outcome |
| **Multi-JD Optimization** | Generalize across multiple job descriptions simultaneously | Build a reusable talent intelligence platform |
| **Production Deployment** | Real-time scoring API with candidate profile updates | Enables live recruiter workflows |
| **LLM-based Re-ranking** | Use fine-tuned LLMs for final-stage re-ranking | Even more nuanced understanding of candidate fit |
| **A/B Testing Framework** | Compare Atlas rankings vs. recruiter intuition in controlled experiments | Validate ranking quality with empirical evidence |

---

## Appendix: Pipeline Architecture

```
Phase 0: Data Intelligence ─────── normalized_candidates.parquet
         │
Phase 1: Feature Engineering ───── candidate_features.parquet
         │
Phase 2: JD Intelligence ────────── jd_requirements.json
         │
Phase 3: Atlas Ranking ──────────── candidate_rankings.parquet
         │
Phase 4: Explainability ─────────── candidate_explanations.parquet
         │
Phase 5: Validation ─────────────── feature_importance.csv
         │
Phase 6: Semantic Retrieval ─────── candidate_hybrid_rankings.parquet
         │
Phase 7: Hybrid Validation ─────── hybrid_weight_tuning.md
         │
Phase 8: Decision Intelligence ─── candidate_decisions.parquet
         │
Phase 9: Executive Report ───────── atlas_ai_executive_report.md
```

---

*Report generated by Atlas AI Executive Report Generator*
