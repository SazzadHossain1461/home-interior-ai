from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api.v1 import auth, users, designs, models_serving, chat, recommendations
import os

app = FastAPI(title='Home Interior AI')

# Static file serving for uploads
uploads_dir = os.path.join(os.path.dirname(__file__), '../../uploads')
app.mount("/uploads", StaticFiles(directory=uploads_dir), name="uploads")

@app.get('/')
def read_root():
    return {"msg": "Welcome to Home Interior AI API"}

# API V1 routes
app.include_router(auth.router, prefix='/api/v1/auth')
app.include_router(users.router, prefix='/api/v1/users')
app.include_router(designs.router, prefix='/api/v1/designs')
app.include_router(models_serving.router, prefix='/api/v1/models')
app.include_router(chat.router, prefix='/api/v1/chat')
app.include_router(recommendations.router, prefix='/api/v1/recommendations')
