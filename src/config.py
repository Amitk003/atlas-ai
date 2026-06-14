"""Centralized configuration for Atlas AI Data Intelligence Layer."""

from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
REPORTS_DIR = PROJECT_ROOT / "reports"
REPORTS_ANALYSIS_DIR = REPORTS_DIR / "analysis"
REPORTS_VALIDATION_DIR = REPORTS_DIR / "validation"
REPORTS_FINAL_DIR = REPORTS_DIR / "final"
PROCESSED_DIR = PROJECT_ROOT / "data_processed"

# Ensure output directories exist
REPORTS_DIR.mkdir(exist_ok=True)
REPORTS_ANALYSIS_DIR.mkdir(exist_ok=True)
REPORTS_VALIDATION_DIR.mkdir(exist_ok=True)
REPORTS_FINAL_DIR.mkdir(exist_ok=True)
PROCESSED_DIR.mkdir(exist_ok=True)

# AI/ML skill keywords for categorization
AI_ML_KEYWORDS = [
    "machine learning", "deep learning", "neural network", "pytorch", "tensorflow",
    "keras", "scikit-learn", "sklearn", "nlp", "natural language processing",
    "computer vision", "cv", "reinforcement learning", "generative ai", "genai",
    "large language model", "llm", "transformer", "attention mechanism",
    "bert", "gpt", "diffusion", "gan", "autoencoder", "embedding",
    "fine-tuning", "fine tuning", "transfer learning", "model training",
    "data science", "statistical modeling", "predictive modeling",
    "mlops", "ml pipeline", "feature engineering", "xgboost", "random forest",
    "gradient boosting", "neural", "cnn", "rnn", "lstm", "rnn",
    "object detection", "image classification", "speech recognition",
    "recommendation system", "time series", "anomaly detection",
]

RETRIEVAL_SEARCH_KEYWORDS = [
    "information retrieval", "search engine", "elasticsearch", "solr",
    "vector search", "semantic search", "rag", "retrieval augmented generation",
    "embedding search", "vector database", "faiss", "pinecone", "weaviate",
    "milvus", "chroma", "qdrant", "annoy", "similarity search",
    "dense retrieval", "sparse retrieval", "bm25", "tf-idf", "tfidf",
    "query understanding", "query expansion", "document ranking",
    "search relevance", "search quality", "ranking", "lucene",
    "inverted index", "full-text search", "keyword search",
]

LLM_KEYWORDS = [
    "large language model", "llm", "gpt", "chatgpt", "openai", "anthropic",
    "claude", "langchain", "llamaindex", "llama index", "prompt engineering",
    "prompt engineering", "rag", "retrieval augmented generation",
    "fine-tuning llm", "instruction tuning", "rlhf", "instruction following",
    "text generation", "chatbot", "conversational ai", "dialogue system",
    "tokenization", "tokenizer", "context window", "inference",
    "model serving", "quantization", "distillation", "agent", "ai agent",
    "function calling", "tool use", "chain of thought", "cot",
    "few-shot learning", "zero-shot", "in-context learning",
]
