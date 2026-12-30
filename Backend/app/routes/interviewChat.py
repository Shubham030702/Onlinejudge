from fastapi import APIRouter, Depends
from app.ai.interview_prep.schema import SaveMessageRequest,CreateConversationRequest 
from app.database import get_db, serialize_doc, to_object_id
from app.session import is_logged_in
from datetime import datetime, timezone
from app.ai.interview_prep.retrieval import hybrid_search
from app.ai.interview_prep.llm_calls.intent import extract_intent
from app.ai.interview_prep.llm_calls.search_response import generate_search_response

router = APIRouter(prefix="/interview-prep", tags=["interview-prep"])

@router.post("/conversation")
async def conversation(
    body: CreateConversationRequest,
    session_user: dict = Depends(is_logged_in)
):
    db = get_db()
    user_id = to_object_id(session_user["id"])
    now = datetime.now(timezone.utc)
    result = await db["interview_conversations"].insert_one({
        "user_id": user_id,
        "title": body.title or "New Chat",
        "created_at": now,
        "updated_at": now
        }
    )
    return {
        "status": 201,
        "conversation_id": str(result.inserted_id)
    }

@router.get("/get_conversations")
async def get_all_conversations(
    session_user: dict = Depends(is_logged_in)
):
    db = get_db()
    user_id = to_object_id(session_user["id"])

    conversations = await db["interview_conversations"].find(
        {"user_id": user_id}
    ).sort("updated_at", -1).to_list(length=None)

    return {
        "status": 200,
        "conversations": serialize_doc(conversations)
    }

@router.post("/saveMessage")
async def saveMessage(
    body: SaveMessageRequest,
    session_user: dict = Depends(is_logged_in)
):
    db = get_db()

    user_id = to_object_id(session_user["id"])
    conv_id = to_object_id(body.conversation_id)

    now = datetime.now(timezone.utc)

    # 1. Verify conversation ownership
    conversation = await db["interview_conversations"].find_one({
        "_id": conv_id,
        "user_id": user_id
    })

    if not conversation:
        return {
            "status": 404,
            "error": "Conversation not found"
        }

    # 2. Save user message
    user_message = await db["conversation_messages"].insert_one({
        "conversation_id": conv_id,
        "user_id": user_id,
        "message": body.content,
        "role": "user",
        "created_at": now
    })

    # 3. Extract intent
    intent = extract_intent(body.content).model_dump()

    # 4. Search relevant problems only when the intent calls for problems/roadmap
    if intent.get("intent") in ("search_problems", "generate_roadmap"):
        filtered_result = hybrid_search(
            query=body.content,
            companies=intent["companies"],
            difficulties=intent["difficulties"],
            topics=intent["topics"]
        )
    else:
        filtered_result = []

    # 5. Generate Gemini response
    response = generate_search_response(
        query=body.content,
        problems=filtered_result
    )

    # 6. Extract original MongoDB problem IDs
    problem_ids = [
        problem["problem_id"]
        for problem in filtered_result
    ]

    # 7. Save assistant message with response + problem IDs
    assistant_message = await db["conversation_messages"].insert_one({
        "conversation_id": conv_id,
        "user_id": user_id,
        "message": response,
        "role": "assistant",
        "problem_ids": problem_ids,
        "created_at": datetime.now(timezone.utc)
    })

    # 8. Update conversation timestamp
    await db["interview_conversations"].update_one(
        {"_id": conv_id},
        {"$set": {"updated_at": datetime.now(timezone.utc)}}
    )

    return {
        "status": 201,
        "assistant_message": {
            "id": str(assistant_message.inserted_id),
            "role": "assistant",
            "content": response,
            "problem_ids": problem_ids
        }
    }


@router.get("/{conversation_id}/get_conversation")
async def get_messages(
    conversation_id: str,
    session_user: dict = Depends(is_logged_in)
):
    db = get_db()

    user_id = to_object_id(session_user["id"])
    conv_id = to_object_id(conversation_id)

    # 1. Verify conversation ownership
    conversation = await db["interview_conversations"].find_one({
        "_id": conv_id,
        "user_id": user_id
    })

    if not conversation:
        return {
            "status": 404,
            "error": "Conversation not found"
        }

    # 2. Fetch messages
    messages = await db["conversation_messages"].find({
        "user_id": user_id,
        "conversation_id": conv_id
    }).sort("created_at", 1).to_list(length=None)

    # 3. Attach problem details to assistant messages
    for message in messages:

        if message.get("role") == "assistant":
            problem_ids = message.get("problem_ids", [])

            problems = []

            if problem_ids:
                problem_object_ids = [
                    to_object_id(problem_id)
                    for problem_id in problem_ids
                ]

                problems = await db["problems"].find({
                    "_id": {"$in": problem_object_ids}
                }).to_list(length=None)

                # Preserve the original recommendation order
                problem_map = {
                    str(problem["_id"]): serialize_doc(problem)
                    for problem in problems
                }

                problems = [
                    problem_map[problem_id]
                    for problem_id in problem_ids
                    if problem_id in problem_map
                ]

            message["problems"] = problems

    return {
        "status": 200,
        "messages": serialize_doc(messages)
    }
