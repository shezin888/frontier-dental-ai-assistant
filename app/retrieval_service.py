from app.vector_store import collection


def retrieve_context(query: str, top_k: int = 3):
    results = collection.query(
        query_texts=[query],
        n_results=top_k,
    )

    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]
    dists = results.get("distances", [[]])[0]

    retrieved = []
    for doc, meta, dist in zip(docs, metas, dists):
        retrieved.append({
            "content": doc,
            "metadata": meta,
            "distance": dist
        })

    return retrieved