from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime
import uuid
import asyncio

router = APIRouter(prefix="/api/payment", tags=["Payment"])

class PaymentRequest(BaseModel):
    card_number: str
    card_holder: str
    expiry_date: str
    cvv: str
    amount: float

class PaymentResponse(BaseModel):
    success: bool
    transaction_id: str
    message: str
    amount: float

@router.post("/process", response_model=PaymentResponse)
async def process_payment(payment: PaymentRequest):
    """
    Simulated payment gateway.
    Accepts any card details and always succeeds.
    Includes a realistic processing delay.
    """
    # Simulate processing time
    await asyncio.sleep(1.5)
    
    # Basic validation (simulated)
    if len(payment.card_number.replace(" ", "")) < 13:
        return PaymentResponse(
            success=False,
            transaction_id="",
            message="Invalid card number",
            amount=payment.amount
        )
    
    if payment.amount <= 0:
        return PaymentResponse(
            success=False,
            transaction_id="",
            message="Invalid amount",
            amount=payment.amount
        )
    
    # Generate transaction ID
    transaction_id = f"TXN-{uuid.uuid4().hex[:12].upper()}"
    
    return PaymentResponse(
        success=True,
        transaction_id=transaction_id,
        message="Payment processed successfully",
        amount=payment.amount
    )
