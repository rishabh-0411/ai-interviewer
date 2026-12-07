import logging

logger = logging.getLogger(__name__)
from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.interview import Interview, InterviewStatus
from app.models.interview_question import InterviewQuestion
from app.repositories.interview_question_repository import (
    InterviewQuestionRepository,
)
from app.schemas.interview import (
    InterviewQuestionCreate,
    InterviewQuestionGenerationRequest,
)
from app.services.interview_question_generation_service import (
    InterviewQuestionGenerationService,
)

class InterviewQuestionService:

    @staticmethod
    def create_question(
        db: Session,
        interview_id: UUID,
        question_data: InterviewQuestionCreate,
    ) -> InterviewQuestion:
        interview = db.get(Interview, interview_id)

        if interview is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Interview not found.",
            )

        return InterviewQuestionRepository.create(
            db,
            interview_id,
            question_data,
        )

    @staticmethod
    def get_questions(
        db: Session,
        interview_id: UUID,
    ) -> list[InterviewQuestion]:
        interview = db.get(Interview, interview_id)

        if interview is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Interview not found.",
            )

        return InterviewQuestionRepository.get_by_interview_id(
            db,
            interview_id,
        )

    @staticmethod
    def get_question(
        db: Session,
        question_id: UUID,
    ) -> InterviewQuestion:
        question = InterviewQuestionRepository.get_by_id(
            db,
            question_id,
        )

        if question is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Interview question not found.",
            )

        return question

    @staticmethod
    def generate_and_save_questions(
        db: Session,
        interview_id: UUID,
        request: InterviewQuestionGenerationRequest,
    ) -> list[InterviewQuestion]:

        interview = db.get(Interview, interview_id)

        if interview is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Interview not found.",
            )

        if interview.status != InterviewStatus.SCHEDULED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Questions can only be generated for scheduled interviews.",
            )

        existing_questions = (
            InterviewQuestionRepository.get_by_interview_id(
                db,
                interview_id,
            )
        )

        if existing_questions:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Questions have already been added to this interview.",
            )

        if not request.include_behavioral and not request.include_technical:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="At least one question category must be selected.",
            )

        try:
            generated_questions = (
                InterviewQuestionGenerationService.generate_questions(
                    request
                )
            )
        except Exception as exc:
            logger.exception("Gemini question generation failed")

            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="Failed to generate interview questions.",
            ) from exc

        return InterviewQuestionRepository.create_many(
            db,
            interview_id,
            generated_questions,
            starting_sequence=1,
        )