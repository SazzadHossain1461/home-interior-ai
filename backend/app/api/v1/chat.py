from fastapi import APIRouter

router = APIRouter()

@router.post('/')
def chat_query():
    return {"msg": "Chat bot endpoint (stub)"}
