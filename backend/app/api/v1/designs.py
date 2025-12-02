from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Request, Form, status
import os, shutil
from app.core.security import get_current_user
from app.db.models import Design, User
from app.db.base import SessionLocal
from app.db import schemas
from typing import Optional, List

router = APIRouter()

MAX_SIZE_MB = 5
UPLOADS_DIR = "uploads"

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post('/upload', response_model=schemas.Design)
def upload_design_image(
    request: Request,
    db=Depends(get_db),
    image: UploadFile = File(...),
    title: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    style: Optional[str] = Form("uploaded")
):
    current_user = get_current_user(request, db)
    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image.")
    contents = image.file.read()
    if len(contents) > MAX_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"Image size should be ≤ {MAX_SIZE_MB}MB.")
    os.makedirs(UPLOADS_DIR, exist_ok=True)
    filename = f"{current_user.id}_{image.filename}"
    file_path = os.path.join(UPLOADS_DIR, filename)
    with open(file_path, "wb") as f:
        f.write(contents)
    new_design = Design(
        title=title,
        description=description,
        style=style,
        image_url=filename,
        ai_result_url=None,
        owner_id=current_user.id,
    )
    db.add(new_design)
    db.commit()
    db.refresh(new_design)
    return new_design

@router.get('/list_uploaded', response_model=List[schemas.Design])
def list_uploaded_images(request: Request, db=Depends(get_db)):
    current_user = get_current_user(request, db)
    designs = db.query(Design).filter(Design.owner_id == current_user.id).order_by(Design.created_at.desc()).all()
    return designs

@router.get('/')
def list_designs():
    return [
        {"id": 1, "style": "traditional", "owner_id": 1}
    ]

@router.delete('/{design_id}', status_code=204)
def delete_design(design_id: int, request: Request, db=Depends(get_db)):
    current_user = get_current_user(request, db)
    design = db.query(Design).filter(Design.id == design_id, Design.owner_id == current_user.id).first()
    if not design:
        raise HTTPException(status_code=404, detail="Design not found")
    # Remove images from disk
    img_path = os.path.join(UPLOADS_DIR, design.image_url or "")
    if os.path.exists(img_path):
        os.remove(img_path)
    if design.ai_result_url:
        ai_path = os.path.join(UPLOADS_DIR, design.ai_result_url)
        if os.path.exists(ai_path):
            os.remove(ai_path)
    db.delete(design)
    db.commit()
    return

@router.put('/{design_id}', response_model=schemas.Design)
def update_design(design_id: int, request: Request, db=Depends(get_db),
                 title: Optional[str] = Form(None),
                 description: Optional[str] = Form(None),
                 style: Optional[str] = Form(None)):
    current_user = get_current_user(request, db)
    design = db.query(Design).filter(Design.id == design_id, Design.owner_id == current_user.id).first()
    if not design:
        raise HTTPException(status_code=404, detail="Design not found")
    if title is not None:
        design.title = title
    if description is not None:
        design.description = description
    if style is not None:
        design.style = style
    db.commit()
    db.refresh(design)
    return design

@router.post('/{design_id}/stylize', response_model=schemas.Design)
def stylize_design(design_id: int, request: Request, db=Depends(get_db)):
    current_user = get_current_user(request, db)
    design = db.query(Design).filter(Design.id == design_id, Design.owner_id == current_user.id).first()
    if not design:
        raise HTTPException(status_code=404, detail="Design not found")
    
    # Use real ML stylization
    from app.services.stylizer import stylize_with_sd
    
    orig = os.path.join(UPLOADS_DIR, design.image_url)
    ai_file = f"ai_{design.image_url}"
    ai_path = os.path.join(UPLOADS_DIR, ai_file)
    
    if os.path.exists(orig):
        success = stylize_with_sd(orig, ai_path, style=design.style)
        if success:
            design.ai_result_url = ai_file
            db.commit()
            db.refresh(design)
        else:
            raise HTTPException(status_code=500, detail="Stylization failed - check server logs")
    else:
        raise HTTPException(status_code=404, detail="Original image not found")
    
    return design
