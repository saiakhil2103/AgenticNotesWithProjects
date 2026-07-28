from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

load_dotenv()

COLLECTION_NAME = "arxiv_papers"
QDRANT_PATH = "qdrant_data"

def get_dense_retriever():
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    client = QdrantClient(path=QDRANT_PATH)
    vectorstore = QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=embeddings,
    )
    return vectorstore

def dense_search(query, k=10):
    vectorstore = get_dense_retriever()
    results = vectorstore.similarity_search_with_score(query, k=k)
    # results: list of (Document, score) — score here is distance-based, lower isn't always "worse" depending on metric
    return results

if __name__ == "__main__":
    hits = dense_search("how does re-ranking improve retrieval quality", k=5)
    for doc, score in hits:
        print(f"[{score:.4f}] {doc.metadata['title'][:60]} (page {doc.metadata['page']})")
        print(doc.page_content[:150].replace("\n", " "))
        print("---")