import json
from pathlib import Path

from app.chunking import chunk_text
from app.vector_store import collection


DOCS_PATH = Path("data/website_docs.json")


def clear_collection():
    existing = collection.get()
    ids = existing.get("ids", [])
    if ids:
        collection.delete(ids=ids)


def ingest_manual_docs():
    ids = []
    documents = []
    metadatas = []

    with open(DOCS_PATH, "r", encoding="utf-8") as f:
        docs = json.load(f)

    for doc in docs:
        chunks = chunk_text(doc["content"], chunk_size=180, overlap=40)

        for i, chunk in enumerate(chunks):
            ids.append(f"{doc['id']}_chunk_{i}")
            documents.append(chunk)
            metadatas.append({
                "url": doc["url"],
                "title": doc["title"],
                "chunk_index": i
            })

    if ids:
        collection.add(ids=ids, documents=documents, metadatas=metadatas)

    print(f"Ingested {len(ids)} chunks")


if __name__ == "__main__":
    clear_collection()
    ingest_manual_docs()