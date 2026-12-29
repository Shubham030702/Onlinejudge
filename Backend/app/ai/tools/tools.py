from langchain_core.tools import tool
from app.database import get_db, to_object_id
from app.rag.retrieval import retrieve_documents

db = get_db()

@tool
async def get_problem_details(problem_id: str) -> dict:
    """Fetch problem details from AceCode using its problem ID."""

    try:
        object_id = to_object_id(problem_id)
    except Exception:
        return {"error": "Invalid problem ID"}

    response = await db["problems"].find_one({
        "_id": object_id
    })
    if not response:
        return {"error": "Problem not found"}

    response["_id"] = str(response["_id"])

    return response

@tool
def search_algorithm_knowledge(query: str) -> list[dict]:
    """
    Search the AceCode algorithm knowledge base for explanations,
    approaches, concepts, and algorithmic problem-solving techniques.
    Use this tool when additional algorithm knowledge is required.
    """

    results = retrieve_documents(
        query=query,
        top_k=3,
        max_distance=0.55
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    if not documents:
        return [{"message": "No relevant algorithm knowledge found."}]

    return [
        {
            "content": doc,
            "metadata": metadata,
            "distance": distance
        }
        for doc, metadata, distance in zip(
            documents, metadatas, distances
        )
    ]