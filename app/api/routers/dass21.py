"""DASS21 assessment endpoints."""
import logging
from uuid import uuid4

from fastapi import APIRouter, HTTPException

from app.api.schemas.dass21 import DASS21CreateRequest, DASS21UserCreateRequest
from app.core.domain.entities import DASS21ScoreModel, classify_severity
from app.infra.db.session import async_db

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/dass21/create")
async def create_dass21_score(request: DASS21CreateRequest):
    """Create a new DASS21 assessment score."""
    try:
        # Calculate total score
        total_score = request.depression_score + request.anxiety_score + request.stress_score

        severity = classify_severity(total_score)

        score_data = DASS21ScoreModel(
            user_id=request.user_id,
            depression_score=request.depression_score,
            anxiety_score=request.anxiety_score,
            stress_score=request.stress_score,
            total_score=total_score,
            severity_level=severity,
            notes=request.notes
        )

        # Insert into MongoDB
        collection = async_db.dass21_scores
        result = await collection.insert_one(score_data.dict())

        return {
            "status": "success",
            "id": str(result.inserted_id),
            "total_score": total_score,
            "severity_level": severity
        }
    except Exception as e:
        logger.exception("Error creating DASS21 score")
        raise HTTPException(status_code=500, detail="Error creating DASS21 score") from e


@router.post("/dass21/create-user")
async def create_dass21_user(request: DASS21UserCreateRequest):
    try:
        user_id = str(uuid4())
        depression_score = request.depression_score
        anxiety_score = request.anxiety_score
        stress_score = request.stress_score
        notes = request.notes
        total_score = depression_score + anxiety_score + stress_score
        severity = classify_severity(total_score)
        score_data = DASS21ScoreModel(
            user_id=user_id,
            depression_score=request.depression_score,
            anxiety_score=request.anxiety_score,
            stress_score=request.stress_score,
            total_score=total_score,
            severity_level=severity,
            notes=request.notes
        )
        collection = async_db.dass21_scores
        await collection.insert_one(score_data.dict())
        return {
            "status": "success",
            "user_id": user_id,
            "total_score": total_score,
            "notes": notes
        }
    except Exception as e:
        logger.exception("Error creating DASS21 score")
        raise HTTPException(status_code=500, detail="Error creating DASS21 score") from e


@router.get("/dass21/{user_id}")
async def get_dass21_scores(user_id: str, limit: int = 10):
    """Get DASS21 scores for a user."""
    try:
        collection = async_db.dass21_scores
        cursor = collection.find({"user_id": user_id}).sort("assessment_date", -1).limit(limit)
        scores = await cursor.to_list(length=limit)

        # Convert ObjectId to string
        for score in scores:
            score['_id'] = str(score['_id'])

        return {
            "user_id": user_id,
            "scores": scores,
            "count": len(scores)
        }
    except Exception as e:
        logger.exception("Error fetching DASS21 scores")
        raise HTTPException(status_code=500, detail="Error fetching DASS21 scores") from e
