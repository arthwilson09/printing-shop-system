import os
import shutil
from datetime import datetime
from typing import List
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File as FastAPIFile
from sqlalchemy.orm import Session
from pathlib import Path
from ..database import get_db
from .. import models

router = APIRouter(prefix="/upload", tags=["upload"])

# Upload directory
UPLOAD_DIR = Path("app/uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {
    'image': ['jpg', 'jpeg', 'png', 'gif', 'webp'],
    'document': ['pdf', 'doc', 'docx', 'txt'],
    'design': ['ai', 'psd', 'eps', 'cdr']
}

@router.post("/design/{order_id}/{product_id}")
async def upload_design(
    order_id: int,
    product_id: int,
    files: List[UploadFile] = FastAPIFile(...),
    db: Session = Depends(get_db)
):
    """Upload custom design files"""
    
    # Check order exists
    order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    saved_files = []
    
    for file in files:
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        original_filename = file.filename
        unique_filename = f"{timestamp}_{order_id}_{product_id}_{original_filename}"
        
        # Create folder
        order_folder = UPLOAD_DIR / f"order_{order_id}"
        order_folder.mkdir(exist_ok=True)
        
        # Save file
        file_path = order_folder / unique_filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        saved_files.append(str(file_path))
    
    return {
        "message": f"Uploaded {len(saved_files)} files",
        "files": saved_files
    }