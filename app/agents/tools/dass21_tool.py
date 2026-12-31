"""DASS21 score lookup tool."""
from datetime import datetime, timedelta
from typing import Dict

from langchain.tools import tool

from app.infra.db.session import sync_db


@tool
def query_dass21_scores(user_id: str, days: int = 30) -> Dict:
    """
    Query DASS21 scores from MongoDB database for a specific user.

    Args:
        user_id: The user ID to query scores for
        days: Number of days to look back (default 30)

    Returns:
        Dictionary containing user's DASS21 scores and history
    """
    # Calculate date range
    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)

    # Query MongoDB
    collection = sync_db.dass21_scores
    scores = list(collection.find({
        "user_id": user_id,
        "assessment_date": {"$gte": start_date, "$lte": end_date}
    }).sort("assessment_date", -1))

    if not scores:
        return {
            "status": "no_data",
            "message": f"No DASS21 scores found for user {user_id} in the last {days} days",
            "user_id": user_id
        }

    # Get latest score
    latest = scores[0]

    # Convert ObjectId to string for JSON serialization
    for score in scores:
        score['_id'] = str(score['_id'])
        score['assessment_date'] = score['assessment_date'].isoformat()

    return {
        "status": "success",
        "user_id": user_id,
        "latest_score": {
            "depression": latest.get("depression_score"),
            "anxiety": latest.get("anxiety_score"),
            "stress": latest.get("stress_score"),
            "total": latest.get("total_score"),
            "severity": latest.get("severity_level"),
            "date": latest.get("assessment_date")
        },
        "history": scores,
        "total_assessments": len(scores)
    }
