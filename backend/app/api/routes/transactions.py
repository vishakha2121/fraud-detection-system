"""
Transaction Routes - Handle transaction scoring and management
"""

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from typing import List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
import uuid

from ...dependencies import get_db, get_redis, get_kafka_producer
from ...schemas.transaction_schema import (
    TransactionCreate, 
    TransactionResponse, 
    TransactionScore,
    TransactionFilter
)
from ...schemas.response_schema import APIResponse
from ...services.realtime_scoring import RealTimeScoringService
from ...services.kafka_producer import KafkaProducerService
from ...models.transaction import Transaction
from ...utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)
scoring_service = RealTimeScoringService()
kafka_service = KafkaProducerService()

@router.post("/score", response_model=TransactionScore)
async def score_single_transaction(
    transaction: TransactionCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    kafka_producer = Depends(get_kafka_producer)
):
    """
    Score a single transaction for fraud risk
    """
    try:
        # Generate transaction ID if not provided
        if not transaction.transaction_id:
            transaction.transaction_id = str(uuid.uuid4())
        
        # Get fraud score
        score_result = await scoring_service.score_transaction(transaction.dict())
        
        # Save to database
        db_transaction = Transaction(
            transaction_id=transaction.transaction_id,
            amount=transaction.amount,
            transaction_type=transaction.transaction_type,
            location=transaction.location,
            device_id=transaction.device_id,
            ip_address=transaction.ip_address,
            user_id=transaction.user_id,
            risk_score=score_result["risk_score"],
            is_fraud=score_result["is_fraud"],
            fraud_probability=score_result["fraud_probability"],
            explanation=score_result["explanation"],
            timestamp=datetime.now()
        )
        db.add(db_transaction)
        db.commit()
        db.refresh(db_transaction)
        
        # Send to Kafka in background
        background_tasks.add_task(
            kafka_service.send_transaction,
            transaction.dict(),
            score_result
        )
        
        return TransactionScore(
            transaction_id=transaction.transaction_id,
            risk_score=score_result["risk_score"],
            is_fraud=score_result["is_fraud"],
            fraud_probability=score_result["fraud_probability"],
            explanation=score_result["explanation"],
            risk_level=score_result["risk_level"],
            timestamp=datetime.now()
        )
    
    except Exception as e:
        logger.error(f"Error scoring transaction: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/batch-score", response_model=List[TransactionScore])
async def score_batch_transactions(
    transactions: List[TransactionCreate],
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Score multiple transactions in batch
    """
    results = []
    for transaction in transactions:
        try:
            score_result = await scoring_service.score_transaction(transaction.dict())
            results.append(TransactionScore(
                transaction_id=transaction.transaction_id or str(uuid.uuid4()),
                risk_score=score_result["risk_score"],
                is_fraud=score_result["is_fraud"],
                fraud_probability=score_result["fraud_probability"],
                explanation=score_result["explanation"],
                risk_level=score_result["risk_level"],
                timestamp=datetime.now()
            ))
        except Exception as e:
            logger.error(f"Error scoring transaction {transaction.transaction_id}: {e}")
            results.append(TransactionScore(
                transaction_id=transaction.transaction_id or "unknown",
                risk_score=0.5,
                is_fraud=False,
                fraud_probability=0.5,
                explanation={"error": str(e)},
                risk_level="unknown",
                timestamp=datetime.now()
            ))
    
    return results

@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: str,
    db: Session = Depends(get_db)
):
    """
    Get transaction details by ID
    """
    transaction = db.query(Transaction).filter(
        Transaction.transaction_id == transaction_id
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    return TransactionResponse(
        id=transaction.id,
        transaction_id=transaction.transaction_id,
        amount=transaction.amount,
        transaction_type=transaction.transaction_type,
        location=transaction.location,
        device_id=transaction.device_id,
        ip_address=transaction.ip_address,
        user_id=transaction.user_id,
        risk_score=transaction.risk_score,
        is_fraud=transaction.is_fraud,
        fraud_probability=transaction.fraud_probability,
        timestamp=transaction.timestamp,
        explanation=transaction.explanation
    )

@router.get("/", response_model=List[TransactionResponse])
async def get_transactions(
    skip: int = 0,
    limit: int = 100,
    user_id: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    min_risk_score: Optional[float] = None,
    db: Session = Depends(get_db)
):
    """
    Get list of transactions with filters
    """
    query = db.query(Transaction)
    
    if user_id:
        query = query.filter(Transaction.user_id == user_id)
    
    if start_date:
        query = query.filter(Transaction.timestamp >= start_date)
    
    if end_date:
        query = query.filter(Transaction.timestamp <= end_date)
    
    if min_risk_score:
        query = query.filter(Transaction.risk_score >= min_risk_score)
    
    transactions = query.order_by(Transaction.timestamp.desc()).offset(skip).limit(limit).all()
    
    return [
        TransactionResponse(
            id=t.id,
            transaction_id=t.transaction_id,
            amount=t.amount,
            transaction_type=t.transaction_type,
            location=t.location,
            device_id=t.device_id,
            ip_address=t.ip_address,
            user_id=t.user_id,
            risk_score=t.risk_score,
            is_fraud=t.is_fraud,
            fraud_probability=t.fraud_probability,
            timestamp=t.timestamp,
            explanation=t.explanation
        ) for t in transactions
    ]

@router.get("/stats/summary")
async def get_transaction_stats(
    days: int = 7,
    db: Session = Depends(get_db)
):
    """
    Get transaction statistics
    """
    start_date = datetime.now() - timedelta(days=days)
    
    total_transactions = db.query(Transaction).filter(
        Transaction.timestamp >= start_date
    ).count()
    
    fraudulent_transactions = db.query(Transaction).filter(
        Transaction.timestamp >= start_date,
        Transaction.is_fraud == True
    ).count()
    
    avg_risk_score = db.query(db.func.avg(Transaction.risk_score)).filter(
        Transaction.timestamp >= start_date
    ).scalar()
    
    return APIResponse(
        success=True,
        data={
            "total_transactions": total_transactions,
            "fraudulent_transactions": fraudulent_transactions,
            "fraud_rate": fraudulent_transactions / total_transactions if total_transactions > 0 else 0,
            "average_risk_score": float(avg_risk_score) if avg_risk_score else 0,
            "period_days": days
        }
    )

@router.post("/{transaction_id}/flag")
async def flag_transaction(
    transaction_id: str,
    is_fraud: bool,
    db: Session = Depends(get_db)
):
    """
    Manually flag/unflag a transaction as fraudulent
    """
    transaction = db.query(Transaction).filter(
        Transaction.transaction_id == transaction_id
    ).first()
    
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    transaction.is_fraud = is_fraud
    transaction.manually_flagged = True
    db.commit()
    
    return APIResponse(
        success=True,
        message=f"Transaction flagged as {'fraudulent' if is_fraud else 'legitimate'}"
    )