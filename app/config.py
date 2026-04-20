from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
CHROMA_DIR = DATA_DIR / "chroma_db"

COLLECTION_NAME = "frontier_support_docs"
EMBED_MODEL = "all-MiniLM-L6-v2"