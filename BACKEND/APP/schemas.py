from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
from decimal import Decimal

# User Schemas
class UserBase(BaseModel):
    username: str
    email: str
    full_name: str

class UserCreate(UserBase):
    password: str
    role: str = "customer"

class User(UserBase):
    id: int
    role: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True

# Product Schemas
class ProductBase(BaseModel):
    name: str
    description: str
    price: float
    cost: Optional[float] = None
    category: str
    sub_category: Optional[str] = None
    image_url: Optional[str] = None
    is_customizable: bool = False
    is_active: bool = True

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Inventory Schemas
class InventoryBase(BaseModel):
    product_id: int
    quantity: int
    reorder_level: int = 10
    max_level: int = 100

class Inventory(InventoryBase):
    id: int
    last_restock_date: Optional[datetime] = None
    
    class Config:
        from_attributes = True

# Order Schemas
class OrderItemBase(BaseModel):
    product_id: int
    quantity: int
    price: float

class OrderCreate(BaseModel):
    items: List[OrderItemBase]
    shipping_address: str
    payment_method: str
    notes: Optional[str] = None
    discount: float = 0
    shipping_fee: float = 0

class Order(BaseModel):
    id: int
    order_number: str
    user_id: int
    total_amount: float
    final_amount: float
    status: str
    payment_status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

# Custom Design Schemas
class CustomDesignCreate(BaseModel):
    order_id: int
    product_id: int
    design_notes: str

class CustomDesign(BaseModel):
    id: int
    order_id: int
    product_id: int
    design_files: str
    design_status: str
    created_at: datetime
    
    class Config:
        from_attributes = True