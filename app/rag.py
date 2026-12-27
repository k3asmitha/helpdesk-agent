from functools import lru_cache
import chromadb
from fastembed import TextEmbedding
from .config import ROOT, MAX_DISTANCE
from .guardrails import clean_document

@lru_cache
def _index():
    model = TextEmbedding("BAAI/bge-small-en-v1.5")
    col = chromadb.EphemeralClient().get_or_create_collection("policies", metadata={"hnsw:space": "cosine"})
    docs, sources = [], []
    for path in sorted((ROOT / "policies").glob("*.md")):
        for chunk in path.read_text(encoding="utf-8").split("\n## ")[1:]:
            title = chunk.splitlines()[0]
            docs.append(clean_document(chunk))
            sources.append({"source": f"{path.name} > {title}"})
    col.upsert(ids=[str(i) for i in range(len(docs))], documents=docs, metadatas=sources,
               embeddings=[v.tolist() for v in model.embed(docs)])
    return model, col

def search(query: str, k: int = 3) -> list[dict]:
    model, col = _index()
    r = col.query(query_embeddings=[next(iter(model.query_embed(query))).tolist()], n_results=k)
    return [{"source": m["source"], "text": d}
            for d, m, dist in zip(r["documents"][0], r["metadatas"][0], r["distances"][0])
            if dist <= MAX_DISTANCE]
