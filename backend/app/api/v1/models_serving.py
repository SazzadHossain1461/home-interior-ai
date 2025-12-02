from fastapi import APIRouter

router = APIRouter()

@router.post('/stylize')
def stylize_image():
    return {"status": "Stylization endpoint stub"}

@router.post('/segment')
def segment_image():
    return {"status": "Segmentation endpoint stub"}
