from fastapi import APIRouter, HTTPException
from datetime import datetime
import logging

from database import get_database
from models.api_models import DataIngestRequest

router = APIRouter(prefix="/api/data", tags=["Data"])
logger = logging.getLogger("shopnex.data")

@router.post("/ingest")
async def ingest_data(request: DataIngestRequest):
    """
    Ingest sales and transactions dataset and store in MongoDB.
    """
    db = get_database()
        
    doc = {
        "sales": [s.dict(exclude_unset=True) for s in request.sales],
        "transactions": request.transactions,
        "ingested_at": datetime.utcnow()
    }
    
    try:
        result = await db.retail_data.insert_one(doc)
        logger.info(f"Successfully ingested data batch with id: {result.inserted_id}")
        return {
            "status": "success",
            "message": f"Ingested {len(request.sales)} sales records and {len(request.transactions)} transactions.",
            "batch_id": str(result.inserted_id)
        }
    except Exception as e:
        logger.error(f"Error ingesting data: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error during ingestion.")
