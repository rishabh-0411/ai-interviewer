
import json

from pydantic import TypeAdapter, ValidationError

from app.ai.gemini_provider import GeminiProvider
from app.models.interview_question import QuestionType
from app.schemas.interview import (
    GeneratedQuestion,
    InterviewQuestionGenerationRequest,
)


class InterviewQuestionGenerationService:

    @staticmethod
    def generate_questions(
        request: InterviewQuestionGenerationRequest,
    ) -> list[GeneratedQuestion]:

        if not request.include_behavioral and not request.include_technical:
            raise ValueError(
                "At least one question category must be selected."
            )

        allowed_types = [question_type.value for question_type in QuestionType]

        prompt = f"""
You are an expert technical interviewer.

Generate exactly {request.total_questions} interview questions
for the following position.

JOB TITLE:
{request.job_title}

JOB DESCRIPTION:
{request.job_description}

DIFFICULTY:
{request.difficulty}

QUESTION REQUIREMENTS:
- Include technical questions: {request.include_technical}
- Include behavioral questions: {request.include_behavioral}
- Make questions relevant to the job description.
- Avoid duplicate or repetitive questions.
- Keep questions clear, realistic, and interview-ready.
- Match the requested difficulty level.

ALLOWED QUESTION TYPES:
{allowed_types}

Return ONLY a valid JSON array.
Each array element must contain exactly these fields:
- question_text: A string containing the interview question.
- question_type: One of the allowed question types.

Do not include Markdown, explanations, or code fences.
"""

        provider = GeminiProvider()
        response = provider.generate_json(prompt)

        try:
            parsed_response = json.loads(response)

            questions = TypeAdapter(
                list[GeneratedQuestion]
            ).validate_python(parsed_response)

        except (json.JSONDecodeError, ValidationError) as exc:
            raise ValueError(
                "Gemini returned invalid interview question data."
            ) from exc

        if len(questions) != request.total_questions:
            raise ValueError(
                f"Expected {request.total_questions} questions, "
                f"but received {len(questions)}."
            )

        return questions
