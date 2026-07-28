import pickle
import re

BM25_INDEX_PATH = "bm25_index.pkl"

def tokenize(text):
    return re.findall(r"\w+", text.lower())

def load_sparse_index():
    with open(BM25_INDEX_PATH, "rb") as f:
        data = pickle.load(f)
    return data["bm25"], data["chunks"]

def sparse_search(query, k=10):
    bm25, chunks = load_sparse_index()
    tokenized_query = tokenize(query)
    scores = bm25.get_scores(tokenized_query)
    ranked_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
    return [(chunks[i], scores[i]) for i in ranked_indices]

if __name__ == "__main__":
    hits = sparse_search("how does re-ranking improve retrieval quality", k=5)
    for doc, score in hits:
        print(f"[{score:.4f}] {doc.metadata['title'][:60]} (page {doc.metadata['page']})")
        print(doc.page_content[:150].replace("\n", " "))
        print("---")