from retrieval.dense_retriever import dense_search
from retrieval.sparse_retriever import sparse_search
from retrieval.fusion import reciprocal_rank_fusion

def hybrid_search(query, dense_k=20, sparse_k=20, top_n=10):
    dense_hits = dense_search(query, k=dense_k)
    sparse_hits = sparse_search(query, k=sparse_k)
    fused = reciprocal_rank_fusion(dense_hits, sparse_hits, top_n=top_n)
    return fused

if __name__ == "__main__":
    results = hybrid_search("how does re-ranking improve retrieval quality", top_n=5)
    for doc, score in results:
        title = doc.metadata.get("title") or "(no title)"
        print(f"[{score:.4f}] {title[:60]} (page {doc.metadata['page']})")
        print(doc.page_content[:150].replace("\n", " "))
        print("---")