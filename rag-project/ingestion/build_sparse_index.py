import pickle 
import re
from rank_bm25 import BM25Okapi

from loaders import load_documents
from chunking import chunk_documents

BM25_INDEX_PATH = 'bm25_index.pkl'

def tokenize(text):
    return re.findall(r'\w+', text.lower())

def build_sparse_index():
    docs = load_documents()
    chunks = chunk_documents(docs)

    tokenized_corpus = [tokenize(c.page_content) for c in chunks]
    bm25 = BM25Okapi(tokenized_corpus)

    with open(BM25_INDEX_PATH, "wb") as f:
        pickle.dump({"bm25": bm25, "chunks": chunks}, f)

    print(f"Built BM25 index over {len(chunks)} chunks -> saved to {BM25_INDEX_PATH}")
    return bm25, chunks

if __name__ == "__main__":
    build_sparse_index()
