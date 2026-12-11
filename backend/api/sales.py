from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, model_validator
from sqlalchemy.orm import Session, joinedload

from api.auth import get_current_user, get_db
from database import Invoice, InvoiceDetail, Product, User
from services.mailer import check_stock_and_notify
from services.pdf_gen import generate_invoice_pdf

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
    if not sale.items or any(i.quantity <= 0 for i in sale.items):
        raise HTTPException(status_code=400, detail="Invalid quantity")

    # Une líneas repetidas del mismo producto para validar el stock contra el total pedido
    wanted: dict[int, int] = {}
    for item in sale.items:
        wanted[item.product_id] = wanted.get(item.product_id, 0) + item.quantity

    try:
        total_amount = 0.0
        sold = []
        for product_id, quantity in wanted.items():
            # UPDATE condicional: el descuento y la validación son una sola operación atómica,
            # así dos ventas concurrentes nunca dejan el stock en negativo.
            res = db.query(Product).filter(
                Product.id == product_id,
                Product.user_id == current_user.id,
                Product.stock >= quantity,
            ).update({Product.stock: Product.stock - quantity}, synchronize_session=False)
            if res == 0:
                exists = db.query(Product).filter(Product.id == product_id, Product.user_id == current_user.id).first()
                if not exists:
                    raise HTTPException(status_code=404, detail=f"Product {product_id} not found")
                raise HTTPException(status_code=400, detail=f"Insufficient stock for {exists.name}")
            product = db.query(Product).filter(Product.id == product_id).first()
            total_amount += product.sale_price * quantity
            sold.append((product, quantity))

        # Colombia UTC-5
        new_invoice = Invoice(
            user_id=current_user.id,
            date=datetime.utcnow() - timedelta(hours=5),
            total_amount=total_amount,
            payment_method=sale.payment_method,
        )
        db.add(new_invoice)
        db.flush()
        for product, quantity in sold:
            db.add(InvoiceDetail(
                invoice_id=new_invoice.id,
                product_id=product.id,
                product_name=product.name,
                quantity=quantity,
                unit_price=product.sale_price,
            ))
        db.commit()  # factura, detalles y stock salen juntos o no salen
    except Exception:
        db.rollback()
        raise

    for product, _ in sold:
        db.refresh(product)
        check_stock_and_notify(product, current_user)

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
