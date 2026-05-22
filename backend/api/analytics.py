from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from database import SessionLocal, Product, User, Invoice, InvoiceDetail
from api.auth import get_current_user, get_db
import pandas as pd

router = APIRouter()

@router.get("/pareto")
def get_pareto_analysis(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    # Calculate utility per product
    # Utility = (Sale Price - Cost Price) * Quantity Sold
    
    results = db.query(
        Product.name,
        func.sum((InvoiceDetail.unit_price - Product.cost_price) * InvoiceDetail.quantity).label("total_utility")
    ).join(InvoiceDetail, Product.id == InvoiceDetail.product_id)\
     .filter(Product.user_id == current_user.id)\
     .group_by(Product.name)\
     .order_by(func.sum((InvoiceDetail.unit_price - Product.cost_price) * InvoiceDetail.quantity).desc())\
     .all()
    
    if not results:
        return {"pareto_data": [], "top_performers": [], "total_utility": 0.0}
    
    df = pd.DataFrame(results, columns=["name", "utility"])
    total_utility = df["utility"].sum()
    
    # Cumulative percentage
    df["cum_utility"] = df["utility"].cumsum()
    df["cum_percentage"] = (df["cum_utility"] / total_utility) * 100
    
    # Pareto identification (Top products that make up ~80% of utility)
    pareto_products = df[df["cum_percentage"] <= 85].to_dict('records') # 85 to be a bit more inclusive
    
    return {
        "pareto_data": df.to_dict('records'),
        "total_utility": float(total_utility),
        "top_performers": pareto_products
    }

@router.get("/summary")
def get_business_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    total_sales = db.query(func.sum(Invoice.total_amount)).filter(Invoice.user_id == current_user.id).scalar() or 0
    total_products = db.query(func.count(Product.id)).filter(Product.user_id == current_user.id).scalar() or 0
    low_stock = db.query(func.count(Product.id)).filter(Product.user_id == current_user.id, Product.stock < 5).scalar() or 0
    
    # Calculate utility total (Profit)
    total_profit = db.query(
        func.sum((InvoiceDetail.unit_price - Product.cost_price) * InvoiceDetail.quantity)
    ).join(Product, InvoiceDetail.product_id == Product.id)\
     .filter(Product.user_id == current_user.id).scalar() or 0

    return {
        "total_sales": float(total_sales),
        "total_products": int(total_products),
        "low_stock_count": int(low_stock),
        "total_profit": float(total_profit)
    }
