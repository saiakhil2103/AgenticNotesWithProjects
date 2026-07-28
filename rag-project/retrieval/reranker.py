from sentence_transformers import CrossEncoder

_model = None

def get_reranker():
    global _model
    if _model is None:
        _model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
    return _model

def rerank(query, candidates, top_k=5):
    model = get_reranker()
    pairs = [(query, doc.page_content) for doc, _ in candidates]
    scores = model.predict(pairs)
    reranked = sorted(zip(candidates, scores), key=lambda x: x[1], reverse=True)
    return [(doc, float(score)) for (doc, _), score in reranked[:top_k]]