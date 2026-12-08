import chromadb

from app.rag.config import (
    CHROMA_PERSIST_DIRECTORY,
    COLLECTION_NAME
)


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

    
