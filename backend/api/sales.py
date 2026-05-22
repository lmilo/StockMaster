from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session, joinedload
from database import SessionLocal, Product, User, Invoice, InvoiceDetail
from api.auth import get_current_user, get_db
from pydantic import BaseModel, model_validator
from datetime import datetime, timedelta
from typing import List
from services.pdf_gen import generate_invoice_pdf
from services.mailer import check_stock_and_notify

router = APIRouter()

class ItemSold(BaseModel):
    product_id: int
    quantity: int

class SaleCreate(BaseModel):
    items: List[ItemSold]
    payment_method: str # Efectivo, Tarjeta, Transferencia

class InvoiceDetailOut(BaseModel):
    id: int
    product_id: int
    product_name: str | None = None
    quantity: int
    unit_price: float
    
    @model_validator(mode="before")
    @classmethod
    def get_name_fallback(cls, data):
        # If product_name is null in DB, try to get it from relationship
        if not getattr(data, 'product_name', None) and getattr(data, 'product', None):
            data.product_name = data.product.name
        return data

    class Config:
        from_attributes = True

class InvoiceOut(BaseModel):
    id: int
    date: datetime
    total_amount: float
    payment_method: str
    details: List[InvoiceDetailOut]
    class Config:
        from_attributes = True

@router.post("/")
def create_sale(sale: SaleCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    total_amount = 0
    items_to_process = []
    
    # Validation
    for item in sale.items:
        db_product = db.query(Product).filter(Product.id == item.product_id, Product.user_id == current_user.id).first()
        if not db_product:
            raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
        if db_product.stock < item.quantity:
            raise HTTPException(status_code=400, detail=f"Insufficient stock for {db_product.name}")
        
        total_amount += db_product.sale_price * item.quantity
        items_to_process.append((db_product, item.quantity))
    
    # Record Sale (UTC-5 Colombia)
    colombia_time = datetime.utcnow() - timedelta(hours=5)
    new_invoice = Invoice(
        user_id=current_user.id,
        date=colombia_time,
        total_amount=total_amount,
        payment_method=sale.payment_method
    )
    db.add(new_invoice)
    db.commit()
    db.refresh(new_invoice)
    
    # Record Details & Update Stock
    for db_product, quantity in items_to_process:
        detail = InvoiceDetail(
            invoice_id=new_invoice.id,
            product_id=db_product.id,
            product_name=db_product.name,
            quantity=quantity,
            unit_price=db_product.sale_price
        )
        db.add(detail)
        db_product.stock -= quantity
        
        # Async-like stock check (simplified)
        check_stock_and_notify(db_product, current_user)
        
    db.commit()
    
    return {"invoice_id": new_invoice.id, "total": total_amount}

@router.get("/history", response_model=List[InvoiceOut])
def get_sales_history(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Invoice).options(
        joinedload(Invoice.details).joinedload(InvoiceDetail.product)
    ).filter(Invoice.user_id == current_user.id).order_by(Invoice.date.desc()).all()

@router.get("/{invoice_id}/pdf")
def get_invoice_pdf(invoice_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    invoice = db.query(Invoice).filter(Invoice.id == invoice_id, Invoice.user_id == current_user.id).first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    # This would return a streaming response or URL
    pdf_content = generate_invoice_pdf(invoice, current_user.store_name)
    return Response(content=pdf_content, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=invoice_{invoice_id}.pdf"})
