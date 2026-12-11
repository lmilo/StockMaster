import io
from typing import Optional

import pandas as pd
import requests
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from api.auth import get_current_user, get_db
from database import Product, User

router = APIRouter()

class ProductCreate(BaseModel):
    barcode: str
    name: str
    cost_price: float = Field(ge=0)
    sale_price: float = Field(ge=0)
    stock: int = Field(ge=0)
    category: str

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    barcode: Optional[str] = None
    cost_price: Optional[float] = Field(default=None, ge=0)
    sale_price: Optional[float] = Field(default=None, ge=0)
    stock: Optional[int] = Field(default=None, ge=0)
    category: Optional[str] = None

@router.get("/lookup/{barcode}")
def lookup_barcode(barcode: str, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Check local DB first
    local_product = db.query(Product).filter(Product.barcode == barcode, Product.user_id == current_user.id).first()
    if local_product:
        return {
            "name": local_product.name,
            "category": local_product.category,
            "exists_locally": True,
            "cost_price": local_product.cost_price,
            "sale_price": local_product.sale_price,
            "stock": local_product.stock
        }

    # If not found locally, check Open Food Facts
    url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if data.get("status") == 1:
                product = data.get("product")
                return {
                    "name": product.get("product_name", ""),
                    "brand": product.get("brands", ""),
                    "category": product.get("categories", "").split(",")[0] if product.get("categories") else "",
                    "exists_locally": False
                }
    except Exception:
        pass
    return {"name": "", "brand": "", "category": "", "exists_locally": False}

@router.post("/")
def create_product(product: ProductCreate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    new_product = Product(
        **product.dict(),
        user_id=current_user.id
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product

@router.get("/")
def list_products(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Product).filter(Product.user_id == current_user.id).all()

@router.put("/{product_id}")
def update_product(product_id: int, product: ProductUpdate, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_product = db.query(Product).filter(Product.id == product_id, Product.user_id == current_user.id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    for key, value in product.dict(exclude_unset=True).items():
        setattr(db_product, key, value)
    
    db.commit()
    db.refresh(db_product)
    
    from services.mailer import check_stock_and_notify
    if product.stock is not None and db_product.stock <= 5:
        # Trigger email if stock manually adjusted downwards
        check_stock_and_notify(db_product, current_user)
        
    return db_product

@router.delete("/{product_id}")
def delete_product(product_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    db_product = db.query(Product).filter(Product.id == product_id, Product.user_id == current_user.id).first()
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(db_product)
    db.commit()
    return {"message": "Product deleted"}

@router.post("/import")
async def import_csv(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    contents = await file.read()
    df = pd.read_csv(io.StringIO(contents.decode('utf-8')))
    
    # Required columns check
    required_columns = ["barcode", "name", "cost_price", "sale_price", "stock", "category"]
    for col in required_columns:
        if col not in df.columns:
            raise HTTPException(status_code=400, detail=f"Missing column: {col}")
    
    products_added = 0
    for _, row in df.iterrows():
        new_product = Product(
            barcode=str(row["barcode"]),
            name=row["name"],
            cost_price=float(row["cost_price"]),
            sale_price=float(row["sale_price"]),
            stock=int(row["stock"]),
            category=row["category"],
            user_id=current_user.id
        )
        db.add(new_product)
        products_added += 1
    
    db.commit()
    return {"message": f"Successfully imported {products_added} products"}
