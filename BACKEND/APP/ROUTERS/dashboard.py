from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from datetime import datetime, timedelta
from ..database import get_db
from .. import models

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)):
    """Get main dashboard statistics"""
    
    today = datetime.now().date()
    start_of_month = today.replace(day=1)
    
    # Total sales (this month)
    total_sales = db.query(func.sum(models.Order.final_amount)).filter(
        models.Order.status == "delivered",
        models.Order.completed_at >= start_of_month
    ).scalar() or 0
    
    # Total orders (this month)
    total_orders = db.query(func.count(models.Order.id)).filter(
        models.Order.created_at >= start_of_month
    ).scalar() or 0
    
    # Pending orders
    pending_orders = db.query(func.count(models.Order.id)).filter(
        models.Order.status.in_(["pending", "processing", "design_approval"])
    ).scalar() or 0
    
    # Low stock items
    low_stock = db.query(func.count(models.Inventory.id)).filter(
        models.Inventory.quantity <= models.Inventory.reorder_level
    ).scalar() or 0
    
    # Total products
    total_products = db.query(func.count(models.Product.id)).filter(
        models.Product.is_active == True
    ).scalar() or 0
    
    # Total customers
    total_customers = db.query(func.count(models.User.id)).filter(
        models.User.role == "customer"
    ).scalar() or 0
    
    # Total staff
    total_staff = db.query(func.count(models.Staff.id)).scalar() or 0
    
    return {
        "total_sales": float(total_sales),
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "low_stock": low_stock,
        "total_products": total_products,
        "total_customers": total_customers,
        "total_staff": total_staff
    }

@router.get("/sales-chart")
def get_sales_chart(days: int = 30, db: Session = Depends(get_db)):
    """Get sales data for chart"""
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    sales_data = db.query(
        func.date(models.Order.completed_at).label('date'),
        func.sum(models.Order.final_amount).label('total'),
        func.count(models.Order.id).label('count')
    ).filter(
        models.Order.status == "delivered",
        models.Order.completed_at >= start_date
    ).group_by(
        func.date(models.Order.completed_at)
    ).all()
    
    return {
        "labels": [data.date.strftime("%Y-%m-%d") for data in sales_data] if sales_data else [],
        "sales": [float(data.total) for data in sales_data] if sales_data else [],
        "counts": [data.count for data in sales_data] if sales_data else []
    }

@router.get("/recent-orders")
def get_recent_orders(limit: int = 10, db: Session = Depends(get_db)):
    """Get recent orders"""
    
    orders = db.query(
        models.Order,
        models.User.full_name.label('customer_name')
    ).join(
        models.User, models.Order.user_id == models.User.id
    ).order_by(
        models.Order.created_at.desc()
    ).limit(limit).all()
    
    return [
        {
            "id": order.Order.id,
            "order_number": order.Order.order_number,
            "customer": order.customer_name,
            "total": float(order.Order.final_amount),
            "status": order.Order.status,
            "created_at": order.Order.created_at
        }
        for order in orders
    ]