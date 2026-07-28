from retrieval.hybrid_retriever import hybrid_search
from retrieval.reranker import rerank

def reranked_search(query, top_n_fused=15, top_k=5):
    fused = hybrid_search(query, top_n=top_n_fused)
    return rerank(query, fused, top_k=top_k)

if __name__ == "__main__":
    results = reranked_search("how does re-ranking improve retrieval quality")
    for doc, score in results:
        title = doc.metadata.get("title") or "(no title)"
        print(f"[{score:.4f}] {title[:60]} (page {doc.metadata['page']})")
        print(doc.page_content[:150].replace("\n", " "))
        print("---")