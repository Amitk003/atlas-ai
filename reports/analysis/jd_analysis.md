# JD Analysis Report

**Generated:** 2026-06-14 14:58:08
**Processing time:** 0.0s

## Job Overview

| Field | Value |
|-------|-------|
| **Title** | Senior AI Engineer — Founding Team |
| **Company** | Redrob AI (Series A AI-native talent intelligence platform) |
| **Location** | Pune/Noida, India (Hybrid — flexible cadence) | Open to relocation candidates from Tier-1 Indian cities |
| **Experience** | 5-9 years (flexible) |
| **Notice period** | <= 30 days preferred |

## Must-Have Skills

- Production experience with embeddings-based retrieval systems (sentence-transformers, OpenAI embeddings, BGE, E5, or similar) deployed to real users.
- Production experience with vector databases or hybrid search infrastructure — Pinecone, Weaviate, Qdrant, Milvus, OpenSearch, Elasticsearch, FAISS, or something similar.
- Strong Python.
- Hands-on experience designing evaluation frameworks for ranking systems — NDCG, MRR, MAP, offline-to-online correlation, A/B test interpretation.

## Nice-to-Have Skills

- LLM fine-tuning experience (LoRA, QLoRA, PEFT)
- Experience with learning-to-rank models (XGBoost-based or neural)
- Prior exposure to HR-tech, recruiting tech, or marketplace products
- Background in distributed systems or large-scale inference optimization
- Open-source contributions in the AI/ML space

## Explicit Disqualifiers

1. Title-chasers.
1. Framework enthusiasts.
1. People who have only worked at consulting firms (TCS, Infosys, Wipro, Accenture, Cognizant, Capgemini, etc.) in their entire career. We've had bad fit experiences in both directions.
1. People whose primary expertise is computer vision, speech, or robotics without significant NLP/IR exposure. We respect your work but you'd be re-learning fundamentals here.
1. People whose work has been entirely on closed-source proprietary systems for 5+ years without external validation (papers, talks, open-source). We need to see how you think, not just trust that you can think.

## Requirement Weights

| Category | Weight |
|----------|--------|
| **retrieval** | ████████████████████ 1.00 |
| **ranking** | ████████████████████ 1.00 |
| **programming** | ████████████████████ 1.00 |
| **evaluation** | ██████████████████░░ 0.90 |
| **leadership** | ████████████████░░░░ 0.80 |
| **startup** | ████████████████░░░░ 0.80 |
| **llm** | ████████████░░░░░░░░ 0.60 |
| **machine_learning** | ████████████░░░░░░░░ 0.60 |
| **hr_tech** | ██████████░░░░░░░░░░ 0.50 |
| **marketplace** | ██████████░░░░░░░░░░ 0.50 |
| **talent_intelligence** | ██████████░░░░░░░░░░ 0.50 |

## Candidate-Fit Target Profile

| Dimension | Target | Description |
|-----------|--------|-------------|
| **technical_depth** | ███████████░░░░░░░░░ 0.583 | Overall ML/systems sophistication |
| **retrieval_expertise** | ██████░░░░░░░░░░░░░░ 0.333 | Deep in retrieval/embeddings/search |
| **llm_expertise** | ██████░░░░░░░░░░░░░░ 0.300 | LLM/fine-tuning depth |
| **startup_readiness** | ████████████████░░░░ 0.800 | Scrappy, ship-fast mentality |
| **leadership** | ████████████████░░░░ 0.800 | Mentoring/team-building |
| **domain_fit** | ███████████████░░░░░ 0.750 | HR-tech/marketplace knowledge |
| **evaluation_rigor** | ██████████████████░░ 0.900 | Metrics/eval frameworks |
| **availability** | ██████████████░░░░░░ 0.700 | Notice period / availability |

**Experience band:** 5-9 years
**Flexibility:** Yes — will consider outside the band

## Disqualification Rules

| Rule | Description | Dimension | Threshold | Penalty |
|------|-------------|-----------|-----------|---------|
| `no_production_experience` | Pure research background without production deployment | experience_band | lt 0.3 | 0.8 |
| `shallow_llm_experience` | Only recent LLM/LangChain projects without pre-LLM ML experience | llm_expertise | lt 0.8 | 0.5 |
| `no_recent_coding` | Hasn't written production code in last 18 months | technical_depth | lt 0.5 | 0.7 |
| `title_chaser` | Frequent job hopping for title progression | startup_readiness | lt 0.4 | 0.6 |
| `framework_only` | Framework enthusiast without systems thinking | technical_depth | lt 0.4 | 0.7 |
| `consulting_only` | Entire career in consulting/services firms | startup_readiness | lt 0.3 | 0.5 |
| `unavailable_candidate` | Not active on platform / very low response rate | availability | lt 0.2 | 0.9 |

## Role Summary

> Let's be honest about this role
We're going to write this JD differently from most. We're a Series A company that just raised our round and we're building a new AI Engineering org from scratch. This is the kind of role where the JD changes every six months because the company changes every six months. So instead of pretending we have a fixed checklist, we're going to tell you what we actually need and what we've gotten wrong before.
If you've spent your career at Google or Meta and you want a we

## First 90 Days

1. Audit what we currently have (it's mostly BM25 + rule-based scoring, working but not great). Identify the 3-4 highest-leverage things to fix.
2. Ship a v2 ranking system that demonstrably improves recruiter-engagement metrics. This will involve embeddings, hybrid retrieval, and probably some LLM-based re-ranking, but the architecture is your call.
3. Set up the evaluation infrastructure — offline benchmarks, online A/B testing, recruiter-feedback loops — so we can keep improving without flying blind.

## Culture Signals

- async-first
- write a lot
- disagree openly
- decide quickly
- move fast
- break things
- scrappy
- product-engineering
- founding team