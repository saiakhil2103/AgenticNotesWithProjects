def reciprocal_rank_fusion(dense_results, sparse_results, k=60, top_n=10):
    """
    dense_results, sparse_results: list of (Document, score) tuples, best-first
    k: RRF constant — 60 is the standard default from the original paper,
       controls how much weight lower ranks still get (higher k = flatter)
    """
    scores = {}
    docs_by_id = {}

    for rank, (doc, _) in enumerate(dense_results):
        cid = doc.metadata["chunk_id"]
        scores[cid] = scores.get(cid, 0) + 1 / (k + rank + 1)
        docs_by_id[cid] = doc

    for rank, (doc, _) in enumerate(sparse_results):
        cid = doc.metadata["chunk_id"]
        scores[cid] = scores.get(cid, 0) + 1 / (k + rank + 1)
        docs_by_id[cid] = doc

    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return [(docs_by_id[cid], score) for cid, score in ranked[:top_n]]