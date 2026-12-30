import chromadb

from app.rag.config import (
    CHROMA_PERSIST_DIRECTORY,
    COLLECTION_NAME
)
from app.rag.embeddings import generate_embeddings

def get_collection(collection_name: str = COLLECTION_NAME):
    client = chromadb.PersistentClient(
        path=CHROMA_PERSIST_DIRECTORY
    )

    collection = client.get_or_create_collection(
        name=collection_name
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
        embeddings = embeddings.tolist() if hasattr(embeddings, "tolist") else embeddings,
        metadatas = metadata
    )


def retrieve_documents(query: str, top_k: int = 3, max_distance: float = 0.55):
    embeddings = generate_embeddings([query])

    if hasattr(embeddings, "tolist"):
        embeddings = embeddings.tolist()

    collection = get_collection()

    results = collection.query(
        query_embeddings=embeddings,
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    filtered = [
        (doc, metadata, distance)
        for doc, metadata, distance in zip(documents, metadatas, distances)
        if distance <= max_distance
    ]

    results["documents"] = [[item[0] for item in filtered]]
    results["metadatas"] = [[item[1] for item in filtered]]
    results["distances"] = [[item[2] for item in filtered]]

    return results
    
def build_context(results):
    documents = results["documents"][0]
    context = "\n\n---\n\n".join(documents)
    return context

if __name__ == "__main__":
    results = retrieve_documents(
        "How does Dijkstra's algorithm work?"
    )
    print(results)
    # context = build_context(results)
    # print(context)