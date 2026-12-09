import chromadb

from app.rag.config import (
    CHROMA_PERSIST_DIRECTORY,
    COLLECTION_NAME
)
from app.rag.embeddings import generate_embeddings

def get_collection():
    client = chromadb.PersistentClient(
        path=CHROMA_PERSIST_DIRECTORY
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME
    )

    return collection


def store_embeddings(chunks, embeddings, collection):

    ids = []
    documents = []
    metadata = []

    for idx,chunk in enumerate(chunks):
       ids.append(f"{chunk.metadata['source']}_{idx}")
       documents.append(chunk.page_content) 
       metadata.append(chunk.metadata)
        
    collection.upsert(
        ids = ids,
        documents = documents,
        embeddings = embeddings.tolist(),
        metadatas = metadata
    )


def retrieve_documents(query: str, top_k: int = 3):
    embeddings = generate_embeddings([query]).tolist()
    collection = get_collection()
    results = collection.query(
        query_embeddings=embeddings,
        n_results = top_k,
        include = ["documents", "metadatas","distances"]
    )
    return results

if __name__ == "__main__":
    results = retrieve_documents(
        "How does Dijkstra's algorithm work?"
    )

    for i in range(len(results["documents"][0])):
        print("\n--- Result", i + 1, "---")
        print("Document:", results["documents"][0][i])
        print("Metadata:", results["metadatas"][0][i])
        print("Distance:", results["distances"][0][i])