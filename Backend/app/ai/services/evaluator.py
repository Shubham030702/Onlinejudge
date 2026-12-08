
import json

from pydantic import ValidationError

from app.ai.llm.gemini import GeminiProvider
from app.ai.prompts.evaluator import EVALUATOR_SYSTEM_PROMPT
from app.schema.ai_evaluator import EvaluationResponse


class EvaluatorService:

    def __init__(self):
        self.gemini = GeminiProvider()

    async def evaluate_code(
        self,
        problem_description: str,
        language: str,
        code: str
    ) -> EvaluationResponse:

        prompt = f"""
        Evaluate the following programming submission.

        PROBLEM DESCRIPTION:
        {problem_description}

        PROGRAMMING LANGUAGE:
        {language}

        SUBMITTED CODE:
        {code}

        Return valid JSON with exactly this structure:

        {{
            "verdict": "Overall assessment",
            "message": "Detailed evaluation of the submitted code",
            "complexity": {{
                "time": "O(n)",
                "space": "O(n)",
                "explanation": "Complexity reasoning"
            }},
            "optimization": {{
                "available": true,
                "approach": "Suggested optimized approach",
                "time_complexity": "O(n)",
                "space_complexity": "O(1)",
                "explanation": "Optimization reasoning"
            }},
            "score": 80
        }}

        Score the submission from 0 to 100.
        Do not claim that the code passed test cases.
        Do not invent execution results.
        """

        try:
            response_text = await self.gemini.generate(
                prompt=prompt,
                system_prompt=EVALUATOR_SYSTEM_PROMPT,
                json_mode=True
            )

            evaluation_data = json.loads(response_text)

            return EvaluationResponse.model_validate(evaluation_data)

        except json.JSONDecodeError as exc:
            raise ValueError(
                "Gemini returned invalid JSON."
            ) from exc

        except ValidationError as exc:
            raise ValueError(
                f"Invalid evaluation response: {exc}"
            ) from exc
