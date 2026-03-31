from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime
from typing import List, Optional
import random
import string
from .. import models, schemas
from ..database import get_db
from passlib.context import CryptContext

router = APIRouter(prefix="/customers", tags=["customers"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ============================================
# CUSTOMER MANAGEMENT
# ============================================

@router.post("/register")
def register_customer(
    username: str,
    email: str,
    password: str,
    full_name: str,
    phone: str = None,
    address: str = None,
    city: str = None,
    db: Session = Depends(get_db)
):
    """Register a new customer"""
    
    # Check if user exists
    existing = db.query(models.User).filter(
        (models.User.username == username) | (models.User.email == email)
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="Username or email already exists")
    
    # Hash password
    hashed_password = pwd_context.hash(password)
    
    # Create user
    new_user = models.User(
        username=username,
        email=email,
        password=hashed_password,
        full_name=full_name,
        role="customer",
        phone=phone,
        address=address,
        city=city,
        created_at=datetime.now()
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create welcome notification
    notification = models.Notification(
        user_id=new_user.id,
        title="Welcome to Printing Shop!",
        message=f"Welcome {full_name}! Start exploring our products.",
        type="system",
        created_at=datetime.now()
    )
    db.add(notification)
    db.commit()
    
    return {
        "message": "Registration successful",
        "user_id": new_user.id,
        "username": new_user.username
    }

@router.post("/login")
def login_customer(
    username: str,
    password: str,
    db: Session = Depends(get_db)
):
    """Login customer"""
    
    user = db.query(models.User).filter(
        (models.User.username == username) | (models.User.email == username)
    ).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not pwd_context.verify(password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if user.role != "customer" and user.role != "admin":
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Update last login
    user.last_login = datetime.now()
    db.commit()
    
    return {
        "message": "Login successful",
        "user_id": user.id,
        "username": user.username,
        "full_name": user.full_name,
        "role": user.role
    }

@router.get("/")
def get_all_customers(
    skip: int = 0,
    limit: int = 100,
    search: str = None,
    db: Session = Depends(get_db)
):
    """Get all customers (Admin only)"""
    
    query = db.query(models.User).filter(models.User.role == "customer")
    
    if search:
        query = query.filter(
            (models.User.username.contains(search)) |
            (models.User.full_name.contains(search)) |
            (models.User.email.contains(search))
        )
    
    customers = query.offset(skip).limit(limit).all()
    
    return [
        {
            "id": c.id,
            "username": c.username,
            "email": c.email,
            "full_name": c.full_name,
            "phone": c.phone,
            "address": c.address,
            "city": c.city,
            "is_active": c.is_active,
            "created_at": c.created_at,
            "last_login": c.last_login,
            "orders_count": db.query(func.count(models.Order.id)).filter(models.Order.user_id == c.id).scalar() or 0
        }
        for c in customers
    ]

@router.get("/{customer_id}")
def get_customer(customer_id: int, db: Session = Depends(get_db)):
    """Get single customer details"""
    
    customer = db.query(models.User).filter(
        models.User.id == customer_id,
        models.User.role == "customer"
    ).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Get customer stats
    total_orders = db.query(func.count(models.Order.id)).filter(models.Order.user_id == customer_id).scalar() or 0
    total_spent = db.query(func.sum(models.Order.final_amount)).filter(
        models.Order.user_id == customer_id,
        models.Order.status == "delivered"
    ).scalar() or 0
    
    return {
        "id": customer.id,
        "username": customer.username,
        "email": customer.email,
        "full_name": customer.full_name,
        "phone": customer.phone,
        "address": customer.address,
        "city": customer.city,
        "province": customer.province,
        "zip_code": customer.zip_code,
        "is_active": customer.is_active,
        "created_at": customer.created_at,
        "last_login": customer.last_login,
        "total_orders": total_orders,
        "total_spent": float(total_spent)
    }

@router.put("/{customer_id}")
def update_customer(
    customer_id: int,
    full_name: str = None,
    phone: str = None,
    address: str = None,
    city: str = None,
    province: str = None,
    zip_code: str = None,
    db: Session = Depends(get_db)
):
    """Update customer information"""
    
    customer = db.query(models.User).filter(
        models.User.id == customer_id,
        models.User.role == "customer"
    ).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    if full_name:
        customer.full_name = full_name
    if phone:
        customer.phone = phone
    if address:
        customer.address = address
    if city:
        customer.city = city
    if province:
        customer.province = province
    if zip_code:
        customer.zip_code = zip_code
    
    db.commit()
    
    return {"message": "Customer updated successfully"}

@router.delete("/{customer_id}")
def delete_customer(customer_id: int, db: Session = Depends(get_db)):
    """Delete customer (Admin only)"""
    
    customer = db.query(models.User).filter(
        models.User.id == customer_id,
        models.User.role == "customer"
    ).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Soft delete
    customer.is_active = False
    db.commit()
    
    return {"message": "Customer deleted successfully"}

# ============================================
# CUSTOMER ORDERS WITH STOCK VALIDATION
# ============================================

def generate_order_number():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_str = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"ORD-{timestamp}-{random_str}"

def update_inventory_stock(db: Session, product_id: int, quantity: int, order_number: str):
    """Update inventory stock and log transaction"""
    
    inventory = db.query(models.Inventory).filter(
        models.Inventory.product_id == product_id
    ).first()
    
    if not inventory:
        raise HTTPException(status_code=404, detail=f"Product {product_id} not found in inventory")
    
    if inventory.quantity < quantity:
        raise HTTPException(status_code=400, detail=f"Insufficient stock for product ID {product_id}")
    
    previous_qty = inventory.quantity
    inventory.quantity -= quantity
    
    # Log inventory transaction
    transaction = models.InventoryTransaction(
        product_id=product_id,
        transaction_type="stock_out",
        quantity=quantity,
        previous_quantity=previous_qty,
        new_quantity=inventory.quantity,
        reason=f"Order #{order_number}"
    )
    db.add(transaction)
    
    return inventory

@router.post("/place-order")
def place_order(
    customer_id: int,
    items: List[dict],  # [{"product_id": 1, "quantity": 2}]
    shipping_address: str,
    payment_method: str = "cash",
    notes: str = None,
    db: Session = Depends(get_db)
):
    """Place an order with stock validation"""
    
    # Validate customer
    customer = db.query(models.User).filter(
        models.User.id == customer_id,
        models.User.is_active == True
    ).first()
    
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    # Calculate totals and validate stock
    total_amount = 0
    order_items = []
    
    for item in items:
        product = db.query(models.Product).filter(
            models.Product.id == item["product_id"],
            models.Product.is_active == True
        ).first()
        
        if not product:
            raise HTTPException(status_code=404, detail=f"Product {item['product_id']} not found")
        
        # Check stock
        inventory = db.query(models.Inventory).filter(
            models.Inventory.product_id == item["product_id"]
        ).first()
        
        if not inventory or inventory.quantity < item["quantity"]:
            raise HTTPException(
                status_code=400, 
                detail=f"Insufficient stock for {product.name}. Available: {inventory.quantity if inventory else 0}"
            )
        
        subtotal = float(product.price) * item["quantity"]
        total_amount += subtotal
        
        order_items.append({
            "product_id": item["product_id"],
            "product_name": product.name,
            "quantity": item["quantity"],
            "price": float(product.price),
            "subtotal": subtotal,
            "is_custom_design": item.get("is_custom_design", False)
        })
    
    # Generate order number
    order_number = generate_order_number()
    
    # Create order
    new_order = models.Order(
        order_number=order_number,
        user_id=customer_id,
        total_amount=total_amount,
        discount=0,
        shipping_fee=0,
        final_amount=total_amount,
        status="pending",
        payment_method=payment_method,
        payment_status="unpaid",
        shipping_address=shipping_address,
        notes=notes,
        created_at=datetime.now()
    )
    
    db.add(new_order)
    db.flush()  # Get order ID without committing
    
    # Create order items and update inventory
    for item_data in order_items:
        order_item = models.OrderItem(
            order_id=new_order.id,
            product_id=item_data["product_id"],
            quantity=item_data["quantity"],
            price=item_data["price"],
            is_custom_design=item_data["is_custom_design"],
            subtotal=item_data["subtotal"]
        )
        db.add(order_item)
        
        # Update inventory (only if not custom design or if custom design uses stock)
        if not item_data["is_custom_design"]:
            update_inventory_stock(db, item_data["product_id"], item_data["quantity"], order_number)
    
    # Log transaction
    transaction = models.CustomerTransaction(
        user_id=customer_id,
        transaction_type="order_placed",
        amount=total_amount,
        description=f"Order #{order_number} placed",
        reference_id=new_order.id
    )
    db.add(transaction)
    
    # Create notification for customer
    notification = models.Notification(
        user_id=customer_id,
        title="Order Placed Successfully!",
        message=f"Your order #{order_number} has been placed. Total: ₱{total_amount:,.2f}",
        type="order",
        link=f"/orders/{new_order.id}",
        created_at=datetime.now()
    )
    db.add(notification)
    
    # Log order status history
    status_history = models.OrderStatusHistory(
        order_id=new_order.id,
        old_status=None,
        new_status="pending",
        changed_by=customer_id,
        reason="Order placed"
    )
    db.add(status_history)
    
    db.commit()
    db.refresh(new_order)
    
    return {
        "success": True,
        "message": "Order placed successfully",
        "order_id": new_order.id,
        "order_number": order_number,
        "total_amount": total_amount,
        "items": order_items
    }

@router.get("/{customer_id}/orders")
def get_customer_orders(
    customer_id: int,
    skip: int = 0,
    limit: int = 50,
    status: str = None,
    db: Session = Depends(get_db)
):
    """Get all orders for a customer"""
    
    query = db.query(models.Order).filter(models.Order.user_id == customer_id)
    
    if status:
        query = query.filter(models.Order.status == status)
    
    orders = query.order_by(models.Order.created_at.desc()).offset(skip).limit(limit).all()
    
    result = []
    for order in orders:
        # Get items count
        items_count = db.query(func.count(models.OrderItem.id)).filter(
            models.OrderItem.order_id == order.id
        ).scalar() or 0
        
        result.append({
            "id": order.id,
            "order_number": order.order_number,
            "total_amount": float(order.total_amount),
            "final_amount": float(order.final_amount),
            "status": order.status,
            "payment_status": order.payment_status,
            "items_count": items_count,
            "created_at": order.created_at,
            "updated_at": order.updated_at
        })
    
    return result

@router.get("/{customer_id}/order/{order_id}")
def get_customer_order_details(
    customer_id: int,
    order_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed order information for a customer"""
    
    order = db.query(models.Order).filter(
        models.Order.id == order_id,
        models.Order.user_id == customer_id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    # Get order items with product details
    items = db.query(
        models.OrderItem,
        models.Product.name.label('product_name'),
        models.Product.image_url
    ).join(
        models.Product, models.OrderItem.product_id == models.Product.id
    ).filter(
        models.OrderItem.order_id == order_id
    ).all()
    
    # Get status history
    status_history = db.query(models.OrderStatusHistory).filter(
        models.OrderStatusHistory.order_id == order_id
    ).order_by(models.OrderStatusHistory.created_at.desc()).all()
    
    return {
        "order": {
            "id": order.id,
            "order_number": order.order_number,
            "total_amount": float(order.total_amount),
            "discount": float(order.discount),
            "shipping_fee": float(order.shipping_fee),
            "final_amount": float(order.final_amount),
            "status": order.status,
            "payment_method": order.payment_method,
            "payment_status": order.payment_status,
            "shipping_address": order.shipping_address,
            "tracking_number": order.tracking_number,
            "notes": order.notes,
            "created_at": order.created_at,
            "processed_at": order.processed_at,
            "completed_at": order.completed_at
        },
        "items": [
            {
                "id": item.OrderItem.id,
                "product_id": item.OrderItem.product_id,
                "product_name": item.product_name,
                "quantity": item.OrderItem.quantity,
                "price": float(item.OrderItem.price),
                "subtotal": float(item.OrderItem.subtotal),
                "is_custom_design": item.OrderItem.is_custom_design,
                "image_url": item.image_url
            }
            for item in items
        ],
        "status_history": [
            {
                "old_status": hist.old_status,
                "new_status": hist.new_status,
                "created_at": hist.created_at,
                "reason": hist.reason
            }
            for hist in status_history
        ]
    }

@router.post("/{customer_id}/cancel-order/{order_id}")
def cancel_order(
    customer_id: int,
    order_id: int,
    reason: str = None,
    db: Session = Depends(get_db)
):
    """Cancel an order and restore inventory"""
    
    order = db.query(models.Order).filter(
        models.Order.id == order_id,
        models.Order.user_id == customer_id
    ).first()
    
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    if order.status not in ["pending", "processing"]:
        raise HTTPException(status_code=400, detail="Order cannot be cancelled at this stage")
    
    old_status = order.status
    order.status = "cancelled"
    order.updated_at = datetime.now()
    
    # Restore inventory for non-custom items
    order_items = db.query(models.OrderItem).filter(
        models.OrderItem.order_id == order_id,
        models.OrderItem.is_custom_design == False
    ).all()
    
    for item in order_items:
        inventory = db.query(models.Inventory).filter(
            models.Inventory.product_id == item.product_id
        ).first()
        
        if inventory:
            previous_qty = inventory.quantity
            inventory.quantity += item.quantity
            
            # Log inventory transaction
            transaction = models.InventoryTransaction(
                product_id=item.product_id,
                transaction_type="stock_in",
                quantity=item.quantity,
                previous_quantity=previous_qty,
                new_quantity=inventory.quantity,
                reason=f"Order #{order.order_number} cancelled"
            )
            db.add(transaction)
    
    # Log transaction
    transaction_log = models.CustomerTransaction(
        user_id=customer_id,
        transaction_type="order_cancelled",
        amount=order.final_amount,
        description=f"Order #{order.order_number} cancelled. Reason: {reason or 'Customer request'}",
        reference_id=order_id
    )
    db.add(transaction_log)
    
    # Log status history
    status_history = models.OrderStatusHistory(
        order_id=order_id,
        old_status=old_status,
        new_status="cancelled",
        changed_by=customer_id,
        reason=reason or "Customer requested cancellation"
    )
    db.add(status_history)
    
    # Create notification
    notification = models.Notification(
        user_id=customer_id,
        title="Order Cancelled",
        message=f"Your order #{order.order_number} has been cancelled.",
        type="order",
        link=f"/orders/{order_id}",
        created_at=datetime.now()
    )
    db.add(notification)
    
    db.commit()
    
    return {"message": "Order cancelled successfully"}

# ============================================
# CUSTOMER TRANSACTIONS
# ============================================

@router.get("/{customer_id}/transactions")
def get_customer_transactions(
    customer_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get transaction history for a customer"""
    
    transactions = db.query(models.CustomerTransaction).filter(
        models.CustomerTransaction.user_id == customer_id
    ).order_by(
        models.CustomerTransaction.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return transactions

# ============================================
# NOTIFICATIONS
# ============================================

@router.get("/{customer_id}/notifications")
def get_notifications(
    customer_id: int,
    unread_only: bool = False,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get notifications for a customer"""
    
    query = db.query(models.Notification).filter(
        models.Notification.user_id == customer_id
    )
    
    if unread_only:
        query = query.filter(models.Notification.is_read == False)
    
    notifications = query.order_by(
        models.Notification.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return notifications

@router.put("/{customer_id}/notifications/{notification_id}/read")
def mark_notification_read(
    customer_id: int,
    notification_id: int,
    db: Session = Depends(get_db)
):
    """Mark notification as read"""
    
    notification = db.query(models.Notification).filter(
        models.Notification.id == notification_id,
        models.Notification.user_id == customer_id
    ).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")
    
    notification.is_read = True
    db.commit()
    
    return {"message": "Notification marked as read"}

@router.put("/{customer_id}/notifications/read-all")
def mark_all_notifications_read(customer_id: int, db: Session = Depends(get_db)):
    """Mark all notifications as read"""
    
    db.query(models.Notification).filter(
        models.Notification.user_id == customer_id,
        models.Notification.is_read == False
    ).update({"is_read": True})
    
    db.commit()
    
    return {"message": "All notifications marked as read"}