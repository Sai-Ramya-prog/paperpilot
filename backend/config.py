import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ── OpenAI ────────────────────────────────────────────────────────────────────
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GPT_MODEL = os.getenv("GPT_MODEL", "gpt-4o-mini")
MAX_TOKENS = int(os.getenv("MAX_TOKENS", 1000))

# ── Embeddings ────────────────────────────────────────────────────────────────
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
EMBEDDING_DIMENSIONS = 1536

# ── ChromaDB ──────────────────────────────────────────────────────────────────
QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
QDRANT_COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "paperpilot_knowledge_base")

# ── Retrieval ─────────────────────────────────────────────────────────────────
TOP_K_RESULTS = int(os.getenv("TOP_K_RESULTS", 5))

# ── Chunking ──────────────────────────────────────────────────────────────────
SECTION_CHUNK_MAX_CHARS = 1500
FALLBACK_CHUNK_SIZE = 800
CHUNK_OVERLAP = 150

# ── Papers Directory ──────────────────────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DL_PAPERS_DIR = os.path.join(BASE_DIR, "papers/dl_papers")
WRITING_GUIDES_DIR = os.path.join(BASE_DIR, "papers/writing_guides")

# ── Paper Metadata Map ────────────────────────────────────────────────────────
PAPER_METADATA = {
    "attention_is_all_you_need.pdf": {
        "paper": "Attention Is All You Need",
        "year": 2017
    },
    "resnet.pdf": {
        "paper": "Deep Residual Learning for Image Recognition",
        "year": 2015
    },
    "gan.pdf": {
        "paper": "Generative Adversarial Networks",
        "year": 2014
    },
    "bert.pdf": {
        "paper": "BERT: Pre-training of Deep Bidirectional Transformers",
        "year": 2018
    },
    "alexnet.pdf": {
        "paper": "ImageNet Classification with Deep Convolutional Neural Networks",
        "year": 2012
    },
    "dropout.pdf": {
        "paper": "Improving Neural Networks by Preventing Co-adaptation of Feature Detectors",
        "year": 2014
    },
    "adam.pdf": {
        "paper": "Adam: A Method for Stochastic Optimization",
        "year": 2014
    },
    "unet.pdf": {
        "paper": "U-Net: Convolutional Networks for Biomedical Image Segmentation",
        "year": 2015
    },
    "yolo.pdf": {
        "paper": "You Only Look Once: Unified, Real-Time Object Detection",
        "year": 2015
    },
    "gpt3.pdf": {
        "paper": "Language Models are Few-Shot Learners (GPT-3)",
        "year": 2020
    },
    "vggnet.pdf": {
        "paper": "Very Deep Convolutional Networks for Large-Scale Image Recognition",
        "year": 2014
    },
    "batch_norm.pdf": {
        "paper": "Batch Normalization: Accelerating Deep Network Training",
        "year": 2015
    },
    "word2vec.pdf": {
        "paper": "Efficient Estimation of Word Representations in Vector Space",
        "year": 2013
    },
    "ddpm.pdf": {
        "paper": "Denoising Diffusion Probabilistic Models",
        "year": 2020
    },
    "vit.pdf": {
        "paper": "An Image is Worth 16x16 Words: Transformers for Image Recognition",
        "year": 2020
    },
    "how_to_write_research_paper.pdf": {
        "paper": "How to Write a Great Research Paper",
        "year": 2016
    },
    "neurips_reviewer_guidelines.pdf": {
        "paper": "NeurIPS Reviewer Guidelines",
        "year": 2024
    },
    "icml_submission_guidelines.pdf": {
        "paper": "ICML Submission Guidelines",
        "year": 2024
    },
    "writing_good_ml_papers.pdf": {
        "paper": "Writing Good Machine Learning Research Papers",
        "year": 2022
    },
    "common_mistakes_ml_papers.pdf": {
        "paper": "Common Mistakes in Machine Learning Papers",
        "year": 2023
    },
}

# ── Validation ────────────────────────────────────────────────────────────────
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY is not set in .env file")
if not QDRANT_URL:
    raise ValueError("QDRANT_URL is not set in .env file")
if not QDRANT_API_KEY:
    raise ValueError("QDRANT_API_KEY is not set in .env file")