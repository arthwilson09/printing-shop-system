from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date, datetime
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/inventory", tags=["inventory"])

@router.get("/")
def get_inventory(
    skip: int = 0,
    limit: int = 100,
    low_stock: bool = False,
    db: Session = Depends(get_db)
):
    """Get all inventory items"""
    query = db.query(
        models.Inventory,
        models.Product.name.label('product_name'),
        models.Product.category
    ).join(models.Product)
    
    if low_stock:
        query = query.filter(models.Inventory.quantity <= models.Inventory.reorder_level)
    
    results = query.offset(skip).limit(limit).all()
    
    return [
        {
            "product_id": inv.Inventory.product_id,
            "product_name": inv.product_name,
            "category": inv.category,
            "quantity": inv.Inventory.quantity,
            "reorder_level": inv.Inventory.reorder_level,
            "max_level": inv.Inventory.max_level,
            "last_restock_date": inv.Inventory.last_restock_date
        }
        for inv in results
    ]

@router.get("/alerts")
def get_low_stock_alerts(db: Session = Depends(get_db)):
    """Get products with low stock"""
    alerts = db.query(
        models.Inventory,
        models.Product.name.label('product_name')
    ).join(models.Product).filter(
        models.Inventory.quantity <= models.Inventory.reorder_level
    ).all()
    
    return [
        {
            "product_id": alert.Inventory.product_id,
            "product_name": alert.product_name,
            "current_stock": alert.Inventory.quantity,
            "reorder_level": alert.Inventory.reorder_level,
            "status": "critical" if alert.Inventory.quantity <= alert.Inventory.reorder_level / 2 else "warning"
        }
        for alert in alerts
    ]

@router.post("/stock-in/{product_id}")
def stock_in(
    product_id: int,
    quantity: int = Query(..., gt=0),
    reason: str = Query(...),
    db: Session = Depends(get_db)
):
    """Add stock to inventory"""
    inventory = db.query(models.Inventory).filter(
        models.Inventory.product_id == product_id
    ).first()
    
    if not inventory:
        raise HTTPException(status_code=404, detail="Product not found")
    
    previous_qty = inventory.quantity
    inventory.quantity += quantity
    inventory.last_restock_date = date.today()
    inventory.last_restock_quantity = quantity
    
    # Log transaction
    transaction = models.InventoryTransaction(
        product_id=product_id,
        transaction_type="stock_in",
        quantity=quantity,
        previous_quantity=previous_qty,
        new_quantity=inventory.quantity,
        reason=reason
    )
    db.add(transaction)
    db.commit()
    
    return {
        "message": "Stock added successfully",
        "product_id": product_id,
        "new_quantity": inventory.quantity
    }

@router.post("/stock-out/{product_id}")
def stock_out(
    product_id: int,
    quantity: int = Query(..., gt=0),
    reason: str = Query(...),
    db: Session = Depends(get_db)
):
    """Remove stock from inventory"""
    inventory = db.query(models.Inventory).filter(
        models.Inventory.product_id == product_id
    ).first()
    
    if not inventory:
        raise HTTPException(status_code=404, detail="Product not found")
    
    if inventory.quantity < quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock")
    
    previous_qty = inventory.quantity
    inventory.quantity -= quantity
    
    # Log transaction
    transaction = models.InventoryTransaction(
        product_id=product_id,
        transaction_type="stock_out",
        quantity=quantity,
        previous_quantity=previous_qty,
        new_quantity=inventory.quantity,
        reason=reason
    )
    db.add(transaction)
    db.commit()
    
    return {
        "message": "Stock removed successfully",
        "product_id": product_id,
        "new_quantity": inventory.quantity
    }

@router.get("/transactions/{product_id}")
def get_transactions(
    product_id: int,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get inventory transaction history"""
    transactions = db.query(models.InventoryTransaction).filter(
        models.InventoryTransaction.product_id == product_id
    ).order_by(
        models.InventoryTransaction.created_at.desc()
    ).offset(skip).limit(limit).all()
    
    return transactions