import logging
from fastapi import APIRouter, HTTPException

from app.schema.ai_evaluator import (
    EvaluationRequest,
    EvaluationResponse
)
from app.ai.services.evaluator import EvaluatorService
from app.database import get_db, to_object_id

db = get_db()

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/ai",
    tags=["AI Evaluator"]
)


@router.post(
    "/evaluate",
    response_model=EvaluationResponse
)
async def evaluate_code(request: EvaluationRequest):

    try:
        # Initialize evaluator service
        evaluator = EvaluatorService()

        problem_id = to_object_id(str(request.problem_id))
    
        if problem_id is None:
            raise HTTPException(
                status_code=400,
                detail="Invalid problem ID"
            )

        problem = await db["problems"].find_one({
            "_id": problem_id
        })
        if not problem:
            raise HTTPException(
                status_code=404,
                detail="Problem not found"
            )

        # Generate evaluation
        result = await evaluator.evaluate_code(
            problem_description=problem.get("statement", ""),
            language=request.language,
            code=request.code
        )

        return result

    except HTTPException:
        raise

    except ValueError as exc:
        logger.exception("Evaluation validation error")
        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Unexpected evaluation error")
        raise HTTPException(
            status_code=500,
            detail="Code evaluation failed."
        ) from exc