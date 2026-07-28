import os 
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.http.models import Distance, VectorParams

from loaders import load_documents
from chunking import chunk_documents

load_dotenv()

COLLECTION_NAME = 'arxiv_papers'
QDRANT_PATH = 'qdrant_data'

def build_dense_index():
    docs = load_documents()
    chunks = chunk_documents(docs)

    embeddings = OpenAIEmbeddings(model='text-embedding-3-small')
    client = QdrantClient(path=QDRANT_PATH)

    if not client.collection_exists(COLLECTION_NAME):
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=1536, distance=Distance.COSINE)
        )
    
    vectorstore = QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=embeddings
    )

    vectorstore.add_documents(chunks)
    print(f"Indexed {len(chunks)} chunks into Qdrant collection '{COLLECTION_NAME}'")
    return vectorstore

if __name__ == '__main__':
    build_dense_index() 