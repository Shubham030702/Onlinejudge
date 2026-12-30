
import asyncio

from app.rag.retrieval import get_collection
from app.ai.interview_prep.config import INTERVIEW_COLLECTION_NAME
from app.database import get_db
from app.rag.embeddings import generate_embeddings
from app.ai.interview_prep.llm_calls.intent import extract_intent
from app.ai.interview_prep.llm_calls.search_response import generate_search_response

def get_interview_collection():
    return get_collection(INTERVIEW_COLLECTION_NAME)


def store_interview_embeddings(
    ids,
    documents,
    embeddings,
    metadata,
    collection
):
    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadata
    )


async def fetch_problems():
    db = get_db()
    problems = await db["problems"].find().to_list(length=None)
    return problems


def retrieve_documents(
    query: str,
    top_k: int = 3
):
    embeddings = generate_embeddings([query])

    collection = get_interview_collection()

    if collection.count() == 0:
        return {
            "ids": [],
            "documents": [],
            "metadatas": [],
            "distances": []
        }

    results = collection.query(
        query_embeddings=embeddings,
        n_results=min(top_k, collection.count()),
        include=["documents", "metadatas", "distances"]
    )

    ids = results["ids"][0]
    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    return {
        "ids": ids,
        "documents": documents,
        "metadatas": metadatas,
        "distances": distances
    }


def hybrid_search(
    query: str,
    companies: list[str] = None,
    difficulties: list[str] = None,
    topics: list[str] = None,
    top_k: int = 10
):
    results = retrieve_documents(query, top_k=top_k)

    ids = results["ids"]
    documents = results["documents"]
    metadatas = results["metadatas"]
    distances = results["distances"]

    filtered_results = []

    for problem_id, doc, metadata, distance in zip(
        ids,
        documents,
        metadatas,
        distances
    ):

        # Company filtering (OR)
        if companies:
            available_companies = [
                c.strip().lower()
                for c in metadata.get("companyTags", "").split(",")
            ]

            if not any(
                company.strip().lower() in available_companies
                for company in companies
            ):
                continue

        # Difficulty filtering (OR)
        if difficulties:
            if metadata.get("difficulty", "").lower() not in [
                d.strip().lower() for d in difficulties
            ]:
                continue

        # Topic filtering (OR)
        if topics:
            available_topics = [
                t.strip().lower()
                for t in metadata.get("topics", "").split(",")
            ]

            if not any(
                topic.strip().lower() in available_topics
                for topic in topics
            ):
                continue

        filtered_results.append({
            "problem_id": problem_id,
            "document": doc,
            "metadata": metadata,
            "distance": distance
        })

    return filtered_results


async def main():
    query = "Find easy binary search problems asked in Google and Amazon interviews"

    intent = extract_intent(query).model_dump()

    filtered_result = hybrid_search(
        query=query,
        companies=intent["companies"],
        difficulties=intent["difficulties"],
        topics=intent["topics"]
    )

    response = generate_search_response(
        query=query,
        problems=filtered_result
    )
    
    print(response)
    
if __name__ == "__main__":
    asyncio.run(main())
