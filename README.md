# 🧭 Atlas AI — Intelligent Candidate Discovery & Ranking System

> A **9-layer intelligence pipeline** that combines structured features, behavioral signals, recruiter reasoning, semantic embeddings, and explainable decisions to surface the best candidates from 100K+ profiles.

![Pipeline](docs/diagrams/01_system_architecture.png)

---

## 📋 Table of Contents

1. [Project Overview](#1-project-overview)
2. [Problem Statement](#2-problem-statement)
3. [Solution Overview](#3-solution-overview)
4. [Atlas AI Architecture](#4-atlas-ai-architecture)
5. [Dataset Statistics](#5-dataset-statistics)
6. [Candidate Intelligence Engine](#6-candidate-intelligence-engine)
7. [Job Intelligence Engine](#7-job-intelligence-engine)
8. [Atlas Ranking Engine](#8-atlas-ranking-engine)
9. [Semantic Intelligence Layer](#9-semantic-intelligence-layer)
10. [Decision Intelligence Layer](#10-decision-intelligence-layer)
11. [Key Findings](#11-key-findings)
12. [Results](#12-results)
13. [Project Structure](#13-project-structure)
14. [Installation](#14-installation)
15. [Running the Project](#15-running-the-project)
16. [Future Work](#16-future-work)

---

## 1. Project Overview

**Atlas AI** is an intelligent candidate discovery and ranking system built for the [Redrob AI](https://redrob.ai) Intelligent Candidate Discovery & Ranking Challenge.

Unlike traditional applicant tracking systems (ATS) that rely on keyword matching, Atlas AI builds a **multi-dimensional intelligence model** for each candidate — combining structured career data, platform behavioral signals, semantic understanding, and recruiter-style reasoning to produce explainable, ranked recommendations.

| Metric | Value |
|--------|-------|
| Candidates processed | **100,051** |
| Features engineered | **29** (50+ raw) |
| Pipeline phases | **9** end-to-end stages |
| Scoring dimensions | **5** (Technical, Experience, Behavior, Availability, Risk) |
| Embedding model | **BAAI/bge-base-en-v1.5** (768-dim) |
| Final output | **Top 100 ranked candidates** with reasoning |

---

## 2. Problem Statement

### Why Traditional Keyword Matching Fails

Traditional candidate screening relies on searching for exact skill keywords in profiles. This approach has three critical flaws:

**1. Implicit fit is missed.** A candidate who built a recommendation system at a product company may never use the word "RAG" or "Pinecone" in their profile — yet they are a strong fit. The keyword matcher has no way to know.

**2. Explicit signals are ignored.** A perfect-on-paper candidate who hasn't logged in for 6 months and has a 5% recruiter response rate is, for hiring purposes, not actually available. A keyword search treats them identically to an active candidate.

**3. No explainability.** Recruiters cannot trust a black-box score. They need to understand *why* a candidate was ranked highly, *what risks* exist, and *what gaps* to probe in an interview.

### The Core Challenge

Given a pool of 100,000+ candidates and a detailed job description, find the top 100 candidates who best match the **actual intent** of the role — not just the surface-level keywords.

---

## 3. Solution Overview

Atlas AI is a **9-layer intelligent pipeline** that solves the problem through progressive intelligence refinement:

```
100,051 Candidates  →  Feature Engineering  →  JD Analysis  →  Atlas Scoring
       →  Explainability  →  Semantic Reranking  →  Decision Intelligence  →  Top 100
```

### What Makes Atlas AI Different

| Layer | What It Does | Why It Matters |
|-------|-------------|----------------|
| **Structured Intelligence** | 50+ engineered features from career history, skills, education | Captures what candidates *have done* |
| **Behavioral Signals** | 15+ platform signals (engagement, activity, responsiveness) | Captures what candidates *are doing now* |
| **Recruiter Reasoning** | Narrative generation, evidence extraction, gap analysis | Explains *why* to the recruiter |
| **Semantic Understanding** | BGE embeddings + cosine similarity on candidate-JD semantics | Catches *implicit fit* that keywords miss |
| **Explainable Decisions** | Confidence scores, risk levels, hire recommendations | Enables *trust and actionability* |

---

## 4. Atlas AI Architecture

Atlas AI uses a **5-layer architecture** with 9 pipeline phases:

![Architecture](docs/diagrams/01_system_architecture.png)

### Data Flow

![Data Flow](docs/diagrams/02_data_flow.png)

The pipeline progresses through clearly defined stages, each producing validated artifacts:

- **Phase 0:** Data normalization and exploration
- **Phase 1:** Feature engineering (29 features across 7 skill categories)
- **Phase 2:** Job description parsing and requirement extraction
- **Phase 3:** Atlas score computation (5-signal weighted scoring)
- **Phase 4:** Explainability (narratives, evidence, gap analysis)
- **Phase 5:** Ranking validation and signal importance analysis
- **Phase 6:** Semantic retrieval and reranking with BGE embeddings
- **Phase 7:** Hybrid ranking validation and weight optimization
- **Phase 8:** Decision intelligence (hire recommendations, confidence, risk)

---

## 5. Dataset Statistics

| Metric | Value |
|--------|-------|
| Total candidates | **100,051** |
| Raw fields per candidate | **249** |
| Skill assessments tracked | **61** distinct skills |
| Duplicates flagged | 50 candidates |
| Candidates with behavioral signals | Varies by signal type |

### Skill Categories Analyzed

| Category | Candidates (non-zero) | % of Pool |
|----------|----------------------|-----------|
| Programming | 99,611 | 99.6% |
| AI/ML | 46,061 | 46.0% |
| Retrieval | 16,935 | 16.9% |
| Vector Databases | 13,385 | 13.4% |
| LLMs | 12,395 | 12.4% |
| Ranking | 7,618 | 7.6% |
| Search | 7,481 | 7.5% |

---

## 6. Candidate Intelligence Engine

The Candidate Intelligence Engine extracts **29 features** across 5 composite dimensions:

### Composite Score Distributions

| Score | Mean | Std | Min | Max |
|-------|------|-----|-----|-----|
| Technical Score | 9.3 | 10.8 | 0.0 | 67.4 |
| Experience Score | 45.9 | 12.6 | 12.0 | 79.2 |
| Behavior Score | 42.3 | 8.6 | 7.5 | 78.0 |
| Availability Score | 57.8 | 17.6 | 35.0 | 100.0 |
| Risk Score | 88.0 | 0.5 | 73.0 | 88.0 |

### Top Behavioral Signals

| Signal | Correlation with Atlas | Lift in Top 100 |
|--------|----------------------|-----------------|
| recruiter_engagement_score | 0.1937 | +22.6% |
| profile_visibility_score | 0.1569 | +18.6% |
| open_to_work | 0.1137 | +72.6% |
| responsiveness_score | 0.1113 | +18.6% |
| github_activity_score | 0.0877 | +106.0% |

---

## 7. Job Intelligence Engine

Atlas AI parses the job description to extract structured requirements, weights, and disqualification rules.

![Scoring Architecture](docs/diagrams/03_atlas_scoring.png)

### Parsed Job Description

| Field | Value |
|-------|-------|
| **Title** | Senior AI Engineer — Founding Team |
| **Company** | Redrob AI (Series A AI-native talent intelligence platform) |
| **Location** | Pune/Noida, India (Hybrid) |
| **Experience** | 5–9 years (flexible) |

### Requirement Extraction

**Must-have skills (4):**
- Production experience with embeddings-based retrieval systems (sentence-transformers, OpenAI embeddings, BGE, E5)
- Production experience with vector databases (Pinecone, Weaviate, Qdrant, Milvus, OpenSearch, FAISS)
- Strong Python
- Hands-on experience with evaluation frameworks (NDCG, MRR, MAP, A/B testing)

**Nice-to-have (5):**
- LLM fine-tuning (LoRA, QLoRA, PEFT)
- Learning-to-rank models (XGBoost, neural)
- HR-tech / recruiting tech / marketplace experience
- Distributed systems / large-scale inference
- Open-source AI/ML contributions

**Explicit disqualifiers (5):**
- Title-chasers optimizing for seniority
- Framework enthusiasts (LangChain tutorial builders)
- Consulting-only career backgrounds (TCS, Infosys, Wipro, etc.)
- Primary expertise in CV, speech, or robotics without NLP/IR exposure
- Entirely closed-source work with no external validation

### Requirement Weights

| Category | Weight |
|----------|--------|
| Retrieval | 1.00 |
| Ranking | 1.00 |
| Programming | 1.00 |
| Evaluation | 0.90 |
| Leadership | 0.80 |
| Startup | 0.80 |
| LLMs | 0.60 |
| Machine Learning | 0.60 |
| HR Tech | 0.50 |

---

## 8. Atlas Ranking Engine

The Atlas Score is a **weighted composite** of 5 dimensions, with disqualification penalties applied:

```
Atlas Score = w₁ × Technical + w₂ × Experience + w₃ × Behavior + w₄ × Availability
            - Disqualification Penalty
```

### Atlas Score Distribution

| Percentile | Score |
|------------|-------|
| P10 | 21.36 |
| P25 | 23.46 |
| P50 (Median) | 26.20 |
| P75 | 33.52 |
| P90 | 39.20 |
| P99 | 50.49 |

### Feature Importance (Correlation with Atlas Score)

| Rank | Feature | Correlation |
|------|---------|-------------|
| 1 | retrieval_skill_count | **0.7030** |
| 2 | vector_db_skill_count | **0.6397** |
| 3 | llm_skill_count | **0.5936** |
| 4 | ai_skill_count | **0.5396** |
| 5 | ranking_skill_count | **0.5275** |
| 6 | search_skill_count | **0.4924** |
| 7 | programming_skill_count | **0.4725** |
| 8 | startup_experience_score | **0.4315** |

---

## 9. Semantic Intelligence Layer

Atlas AI doesn't stop at structured scoring. It uses **dense semantic embeddings** to catch implicit fit that keyword and feature-based scoring miss.

![Candidate Journey](docs/diagrams/04_candidate_journey.png)

### Embedding Model

- **Model:** BAAI/bge-base-en-v1.5
- **Dimensions:** 768
- **Similarity:** Cosine similarity between candidate and JD semantic documents

### Semantic Document Construction

**Candidate document:** `candidate_summary + selection_reason + top_evidence`

**JD document:** `must-have requirements + preferred requirements + fit dimensions + disqualifiers`

### Hybrid Scoring Formula

```
Final Score = 0.80 × Atlas Score + 0.20 × Semantic Similarity
```

The hybrid weights were tuned through validation experiments to balance structural intelligence with semantic understanding.

### Hybrid Validation Results

| Metric | Value |
|--------|-------|
| Candidates reranked | 1,000 |
| Mean semantic similarity | 39.28 |
| Top 100 overlap with Atlas-only | 29% |
| Candidates promoted into Top 100 | 71 |
| Candidates demoted from Top 100 | 71 |

The 71% reshuffle rate confirms that semantic reranking meaningfully reorders candidates — catching high-fit profiles that pure structural scoring undervalues.

---

## 10. Decision Intelligence Layer

Beyond scoring, Atlas AI provides **actionable hiring intelligence**:

### Hire Recommendation Distribution

| Decision | Count | Percentage |
|----------|-------|------------|
| **Strong Hire** | 2 | 0.2% |
| **Hire** | 47 | 4.7% |
| **Consider** | 537 | 53.7% |
| **Reject** | 414 | 41.4% |

### Risk Assessment

| Risk Level | Count | Percentage |
|------------|-------|------------|
| Low Risk | 664 | 66.4% |
| Medium Risk | 331 | 33.1% |
| High Risk | 5 | 0.5% |

### Confidence Scoring

| Decision | Mean Confidence |
|----------|----------------|
| Strong Hire | **78.0%** |
| Hire | **64.2%** |
| Overall | 43.0% |

### Explainability Output

For every candidate, Atlas AI generates:
- **Candidate summary** — recruiter-style 2–4 sentence narrative
- **Selection reason** — why the candidate was ranked highly
- **Top evidence** — strongest skills, experience, and behavioral signals
- **Missing requirements** — gaps the recruiter should probe

---

## 11. Key Findings

### 🏆 Top Predictive Features

| Finding | Evidence |
|---------|----------|
| **Retrieval skills are the #1 predictor** | `retrieval_skill_count` correlation = **0.7030** |
| **Vector database expertise is #2** | `vector_db_skill_count` correlation = **0.6397** |
| **GitHub activity is the #1 behavioral signal** | **+106% lift** in top 100 vs. pool average |
| **Startup experience is a strong differentiator** | `startup_experience_score` correlation = **0.4315** |
| **Years of experience is a weak predictor** | `years_experience` correlation = **0.0624** |

### 🔍 Behavioral Signal Insights

| Signal | Lift in Top 100 | Implication |
|--------|-----------------|-------------|
| github_activity_score | **+106.0%** | Strongest signal of technical engagement |
| open_to_work | **+72.6%** | Availability boosts ranking significantly |
| recruiter_engagement_score | +22.6% | Active candidates surface higher |
| profile_visibility_score | +18.6% | Well-profiled candidates get preference |

### 💡 Key Insight

> **Years of experience is nearly irrelevant (r = 0.0624) while retrieval skill depth is the dominant predictor (r = 0.7030).** Atlas AI correctly identifies that *what* a candidate can do matters far more than *how long* they've been doing it.

---

## 12. Results

### Top 10 Candidates (Final Hybrid Rankings)

| Rank | Candidate | Score | Decision | Confidence | Risk |
|------|-----------|-------|----------|------------|------|
| 1 | CAND_0051486 | 66.57 | Hire | 60% | Low |
| 2 | CAND_0081846 | 66.21 | Strong Hire | 78% | Low |
| 3 | CAND_0011687 | 66.06 | Hire | 62% | Medium |
| 4 | CAND_0093547 | 65.63 | Hire | 72% | Low |
| 5 | CAND_0051004 | 65.61 | Consider | 57% | Medium |
| 6 | CAND_0068351 | 65.34 | Strong Hire | 78% | Low |
| 7 | CAND_0079064 | 64.58 | Hire | 68% | Low |
| 8 | CAND_0002025 | 64.32 | Hire | 74% | Low |
| 9 | CAND_0065878 | 64.19 | Hire | 67% | Low |
| 10 | CAND_0033861 | 64.15 | Hire | 61% | Low |

### Top Candidate Profile

**CAND_0051486** — Hybrid Score: **66.57**

> Mid-level engineer (AI Specialist) with expertise in Pinecone, Vector Search, TensorFlow. Demonstrates startup experience with high recruiter engagement and strong profile visibility. Technical score: 46/100.

**Why selected:** Strong retrieval expertise, ranking systems, LLM experience, startup readiness, top-quartile recruiter engagement, strong profile visibility, low-risk profile.

### Ranking Quality Observations

- The hybrid ranking surfaces candidates with strong semantic alignment who may have been ranked lower by purely structural signals
- Candidate CAND_0051486 achieved the highest hybrid score despite a moderate Atlas score — demonstrating that semantic understanding catches fit that structured scoring misses
- The promotion/demotion analysis confirms that semantic reranking introduces meaningful diversity without abandoning structural quality

---

## 13. Project Structure

```
atlas-ai/
├── README.md                      # This file
├── requirements.txt               # Python dependencies
├── run_all.py                     # Master pipeline orchestrator
│
├── src/                           # Source code
│   ├── config.py                  # Project paths and constants
│   ├── __init__.py
│   │
│   ├── # Pipeline orchestrators (run via run_all.py)
│   ├── pipeline.py                # Phase 0: Data Intelligence
│   ├── feature_pipeline.py        # Phase 1: Feature Engineering
│   ├── jd_pipeline.py             # Phase 2: JD Intelligence
│   ├── ranking_pipeline.py        # Phase 3: Atlas Ranking
│   ├── explanation_pipeline.py    # Phase 4: Explainability
│   ├── validation_pipeline.py     # Phase 5: Validation
│   ├── hybrid_pipeline.py         # Phase 6: Semantic Retrieval
│   ├── hybrid_validation_pipeline.py # Phase 7: Hybrid Validation
│   ├── decision_pipeline.py       # Phase 8: Decision Intelligence
│   ├── generate_submission.py     # Submission CSV generation
│   ├── jd_full.txt                # Job description
│   │
│   ├── data/                      # Data layer modules
│   │   ├── data_loader.py         # Parquet/JSON/CSV ingestion
│   │   ├── exploration.py         # Dataset profiling
│   │   └── quality_analysis.py    # Duplicate & anomaly detection
│   │
│   ├── candidate/                 # Candidate intelligence modules
│   │   ├── feature_engineering.py # 29-feature candidate profiles
│   │   ├── candidate_analysis.py  # Experience, titles, education
│   │   ├── candidate_fit.py       # JD-candidate fit dimensions
│   │   ├── candidate_skill_mapper.py # Skills → canonical categories
│   │   ├── skills_analysis.py     # Skill distribution analysis
│   │   ├── career_analysis.py     # Career progression analysis
│   │   ├── behavioral_analysis.py # Behavioral signal analysis
│   │   └── behavioral_discovery.py # Signal ranking & discovery
│   │
│   ├── job/                       # Job intelligence modules
│   │   ├── jd_parser.py           # JD → structured requirements
│   │   ├── skill_normalizer.py    # Skill canonicalization
│   │   ├── requirement_matcher.py # Candidate ↔ JD matching
│   │   └── requirement_weights.py # Category weight generation
│   │
│   ├── ranking/                   # Ranking & scoring modules
│   │   ├── atlas_scorer.py        # 5-dimensional Atlas scoring
│   │   ├── hybrid_scorer.py       # Semantic + structural hybrid
│   │   ├── ranking_analysis.py    # Feature importance & separation
│   │   ├── semantic_docs.py       # Semantic document construction
│   │   └── embedding_engine.py    # BGE embedding model
│   │
│   ├── explainability/            # Explainability modules
│   │   ├── narrative_builder.py   # Recruiter-style narratives
│   │   ├── evidence_extractor.py  # Evidence extraction
│   │   ├── explanation_generator.py # Selection reason generation
│   │   └── gap_analyzer.py        # Candidate gap analysis
│   │
│   ├── decision/                  # Decision intelligence
│   │   └── decision_engine.py     # Hire/reject + confidence + risk
│   │
│   ├── validation/                # Validation modules
│   │   ├── sensitivity_analysis.py # Weight sensitivity testing
│   │   └── hybrid_validation.py   # Semantic vs structural validation
│   │
│   └── reporting/                 # Report generation
│       ├── executive_report.py    # Executive summary report
│       └── report_generator.py    # Phase 0 report generation
│
├── data_processed/                # Pipeline output artifacts
│   ├── normalized_candidates.parquet
│   ├── candidate_features.parquet
│   ├── candidate_rankings.parquet
│   ├── candidate_explanations.parquet
│   ├── candidate_hybrid_rankings.parquet
│   ├── candidate_decisions.parquet
│   ├── jd_requirements.json
│   └── candidate_skill_profile.json
│
├── reports/                       # Analysis reports
│   ├── analysis/                  # Feature & signal analysis
│   │   ├── feature_summary.md
│   │   ├── behavioral_signals.csv
│   │   ├── jd_analysis.md
│   │   └── ... (14 files)
│   ├── validation/                # Ranking validation reports
│   │   ├── sensitivity_analysis.md
│   │   ├── feature_importance.csv
│   │   ├── hybrid_ranking_validation.md
│   │   └── ... (10 files)
│   └── final/                     # Final deliverables
│       ├── atlas_ai_executive_report.md
│       ├── top_100_candidates.csv
│       ├── top_100_dossier.md
│       └── top_100_decision_board.md
│
├── final_submission/              # Competition output
│   └── top_100_candidates.csv
│
└── docs/diagrams/                 # Architecture diagrams
    ├── 01_system_architecture.png
    ├── 02_data_flow.png
    ├── 03_atlas_scoring.png
    ├── 04_candidate_journey.png
    ├── 05_traditional_vs_atlas.png
    └── *.mmd                     # Mermaid source files
```

---

## 14. Installation

### Prerequisites

- Python 3.10+
- Node.js (for Mermaid diagram rendering)

### Setup

```bash
# Clone the repository
git clone https://github.com/redrob-ai/atlas-ai.git
cd atlas-ai

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### Dependencies

| Package | Purpose |
|---------|---------|
| pandas | Data manipulation and analysis |
| pyarrow | Parquet file I/O |
| numpy | Numerical computation |
| tqdm | Progress bars |
| sentence-transformers | BGE embedding model (pulls in torch, transformers) |

---

## 15. Running the Project

### Run Full Pipeline

```bash
python run_all.py
```

This executes all 10 phases end-to-end sequentially.

### Run Specific Phases

```bash
# Resume from Phase 3 (useful after fixing a bug)
python run_all.py --start 3

# Run only phases 3–8
python run_all.py --start 3 --end 8

# Use a custom job description
python run_all.py --jd path/to/custom_jd.txt
```

### Run Individual Phases

```bash
python -m src.pipeline                    # Phase 0: Data Intelligence
python -m src.feature_pipeline            # Phase 1: Feature Engineering
python -m src.jd_pipeline                 # Phase 2: JD Intelligence
python -m src.ranking_pipeline            # Phase 3: Atlas Ranking
python -m src.explanation_pipeline        # Phase 4: Explainability
python -m src.validation_pipeline         # Phase 5: Validation
python -m src.hybrid_pipeline             # Phase 6: Semantic Retrieval
python -m src.hybrid_validation_pipeline  # Phase 7: Hybrid Validation
python -m src.decision_pipeline           # Phase 8: Decision Intelligence
python src/reporting/executive_report.py  # Executive Report
python src/generate_submission.py         # Submission CSV
```

### Output

After running the full pipeline:

| Output | Location |
|--------|----------|
| Ranked candidates | `final_submission/top_100_candidates.csv` |
| Executive report | `reports/atlas_ai_executive_report.md` |
| Architecture diagrams | `docs/diagrams/*.png` |
| All intermediate data | `data_processed/*.parquet` |
| Analysis reports | `reports/*.md` and `reports/*.csv` |

---

## 16. Future Work

| Direction | Description | Impact |
|-----------|-------------|--------|
| **Active Learning** | Use recruiter feedback to continuously refine scoring weights | Ranking improves with every interaction |
| **Recruiter Feedback Loops** | Track which candidates recruiters actually shortlist vs. Atlas recommendations | Close the loop between prediction and outcome |
| **Multi-JD Optimization** | Generalize across multiple job descriptions simultaneously | Build a reusable talent intelligence platform |
| **Production Deployment** | Real-time scoring API with candidate profile updates | Enables live recruiter workflows |
| **LLM-based Re-ranking** | Use fine-tuned LLMs for final-stage re-ranking | More nuanced understanding of candidate fit |
| **A/B Testing Framework** | Compare Atlas rankings vs. recruiter intuition in controlled experiments | Validate ranking quality empirically |

---

## 🏗️ Traditional ATS vs Atlas AI

![Comparison](docs/diagrams/05_traditional_vs_atlas.png)

| Dimension | Traditional ATS | Atlas AI |
|-----------|----------------|----------|
| **Matching** | Keyword search | Multi-signal intelligence |
| **Signals** | Resume text only | 50+ features + 15+ behavioral signals |
| **Scoring** | Simple keyword count | 5-dimensional weighted scoring |
| **Reranking** | None | Semantic embedding reranking |
| **Explainability** | Black-box scores | Full narratives, evidence, and gaps |
| **Availability** | Ignored | Weighted into final score |
| **Disqualification** | Manual filters | Automated rule engine |

---

## 📄 License

This project was developed for the **Redrob AI Intelligent Candidate Discovery & Ranking Challenge**.

---

<p align="center">
  Built with 🧭 by <b>Atlas AI</b> — Intelligent Candidate Discovery & Ranking System
</p>
