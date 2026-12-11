import datetime
import os

from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, create_engine, text
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./stockmaster.db")
# Neon/Heroku entregan "postgres://", SQLAlchemy exige "postgresql://"
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=_connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)
    store_name = Column(String)
    reset_token = Column(String, nullable=True)
    reset_token_expires = Column(DateTime, nullable=True)

    products = relationship("Product", back_populates="owner")
    invoices = relationship("Invoice", back_populates="owner")

class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    barcode = Column(String, index=True)
    name = Column(String)
    cost_price = Column(Float)
    sale_price = Column(Float)
    stock = Column(Integer)
    category = Column(String)

    owner = relationship("User", back_populates="products")

class Invoice(Base):
    __tablename__ = "invoices"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    date = Column(DateTime, default=datetime.datetime.utcnow)
    total_amount = Column(Float)
    payment_method = Column(String) # Efectivo, Tarjeta, Transferencia

    owner = relationship("User", back_populates="invoices")
    details = relationship("InvoiceDetail", back_populates="invoice")

class InvoiceDetail(Base):
    __tablename__ = "invoice_details"
    id = Column(Integer, primary_key=True, index=True)
    invoice_id = Column(Integer, ForeignKey("invoices.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    product_name = Column(String)
    quantity = Column(Integer)
    unit_price = Column(Float)

    invoice = relationship("Invoice", back_populates="details")
    product = relationship("Product")

def init_db():
    Base.metadata.create_all(bind=engine)
    # Simple auto-migration for new columns
    with engine.connect() as conn:
        # Migration for User columns
        for col in ["reset_token VARCHAR", "reset_token_expires DATETIME"]:
            try:
                conn.execute(text(f"ALTER TABLE users ADD COLUMN {col}"))
                conn.commit()
            except Exception:
                conn.rollback()
        
        # Migration for InvoiceDetail columns
        try:
            conn.execute(text("ALTER TABLE invoice_details ADD COLUMN product_name VARCHAR"))
            conn.commit()
        except Exception:
            conn.rollback()
