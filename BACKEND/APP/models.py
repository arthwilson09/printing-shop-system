from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, Boolean, Enum, DECIMAL, Date
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base
import enum

# Enums
class UserRole(str, enum.Enum):
    ADMIN = "admin"
    STAFF = "staff"
    CUSTOMER = "customer"

class OrderStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    DESIGN_APPROVAL = "design_approval"
    PRINTING = "printing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

# User Model
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True)
    email = Column(String(100), unique=True, index=True)
    password = Column(String(255))
    full_name = Column(String(100))
    role = Column(Enum(UserRole), default=UserRole.CUSTOMER)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime)
    
    orders = relationship("Order", back_populates="user")
    staff_profile = relationship("Staff", back_populates="user", uselist=False)

# Staff Model
class Staff(Base):
    __tablename__ = "staff"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    staff_code = Column(String(50), unique=True)
    position = Column(String(100))
    salary = Column(DECIMAL(10,2))
    hire_date = Column(Date)
    phone = Column(String(20))
    address = Column(Text)
    
    user = relationship("User", back_populates="staff_profile")
    activities = relationship("StaffActivityLog", back_populates="staff")

# Staff Activity Log
class StaffActivityLog(Base):
    __tablename__ = "staff_activity_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    staff_id = Column(Integer, ForeignKey("staff.id"))
    action_type = Column(String(50))
    description = Column(Text)
    ip_address = Column(String(45))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    staff = relationship("Staff", back_populates="activities")

# Product Model
class Product(Base):
    __tablename__ = "products"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), index=True)
    description = Column(Text)
    price = Column(DECIMAL(10,2))
    cost = Column(DECIMAL(10,2))
    category = Column(String(100))
    sub_category = Column(String(100))
    image_url = Column(String(500))
    is_customizable = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    created_by = Column(Integer, ForeignKey("staff.id"))
    updated_at = Column(DateTime)
    updated_by = Column(Integer, ForeignKey("staff.id"))
    
    inventory = relationship("Inventory", back_populates="product", uselist=False)
    order_items = relationship("OrderItem", back_populates="product")

# Inventory Model
class Inventory(Base):
    __tablename__ = "inventory"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), unique=True)
    quantity = Column(Integer, default=0)
    reorder_level = Column(Integer, default=10)
    max_level = Column(Integer, default=100)
    last_restock_date = Column(Date)
    last_restock_quantity = Column(Integer)
    
    product = relationship("Product", back_populates="inventory")
    transactions = relationship("InventoryTransaction", back_populates="product")

# Inventory Transaction
class InventoryTransaction(Base):
    __tablename__ = "inventory_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"))
    transaction_type = Column(Enum('stock_in', 'stock_out', 'adjustment', 'return'))
    quantity = Column(Integer)
    previous_quantity = Column(Integer)
    new_quantity = Column(Integer)
    reason = Column(Text)
    performed_by = Column(Integer, ForeignKey("staff.id"))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    product = relationship("Product")
    staff = relationship("Staff")

# Custom Design
class CustomDesign(Base):
    __tablename__ = "custom_designs"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    user_id = Column(Integer, ForeignKey("users.id"))
    design_files = Column(Text)
    design_notes = Column(Text)
    design_status = Column(Enum('pending', 'approved', 'rejected', 'revision'), default='pending')
    approved_by = Column(Integer, ForeignKey("staff.id"))
    approved_at = Column(DateTime)
    rejection_reason = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    order = relationship("Order", back_populates="designs")
    product = relationship("Product")
    user = relationship("User")

# Order Model
class Order(Base):
    __tablename__ = "orders"
    
    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(50), unique=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    staff_id = Column(Integer, ForeignKey("staff.id"))
    total_amount = Column(DECIMAL(10,2))
    discount = Column(DECIMAL(10,2), default=0)
    shipping_fee = Column(DECIMAL(10,2), default=0)
    final_amount = Column(DECIMAL(10,2))
    status = Column(Enum(OrderStatus), default=OrderStatus.PENDING)
    payment_method = Column(Enum('cash', 'gcash', 'paymaya', 'bank_transfer'))
    payment_status = Column(Enum('unpaid', 'paid', 'refunded'), default='unpaid')
    shipping_address = Column(Text)
    tracking_number = Column(String(100))
    notes = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime)
    processed_at = Column(DateTime)
    completed_at = Column(DateTime)
    
    user = relationship("User", back_populates="orders")
    staff = relationship("Staff")
    items = relationship("OrderItem", back_populates="order")
    designs = relationship("CustomDesign", back_populates="order")

# Order Item
class OrderItem(Base):
    __tablename__ = "order_items"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id"))
    quantity = Column(Integer)
    price = Column(DECIMAL(10,2))
    is_custom_design = Column(Boolean, default=False)
    design_id = Column(Integer, ForeignKey("custom_designs.id"))
    subtotal = Column(DECIMAL(10,2))
    
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")

    # Add these new classes after the existing models

# Customer Transaction Model
class CustomerTransaction(Base):
    __tablename__ = "customer_transactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    transaction_type = Column(Enum('order_placed', 'payment_made', 'design_uploaded', 'order_cancelled', 'refund'))
    amount = Column(DECIMAL(10,2), default=0)
    description = Column(Text)
    reference_id = Column(Integer)  # order_id or design_id
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", foreign_keys=[user_id])

# Notification Model
class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String(200))
    message = Column(Text)
    type = Column(Enum('order', 'design', 'payment', 'system'), default='system')
    is_read = Column(Boolean, default=False)
    link = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    user = relationship("User", foreign_keys=[user_id])

# Order Status History Model
class OrderStatusHistory(Base):
    __tablename__ = "order_status_history"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    old_status = Column(String(50))
    new_status = Column(String(50))
    changed_by = Column(Integer)  # user_id or staff_id
    reason = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    order = relationship("Order", foreign_keys=[order_id])