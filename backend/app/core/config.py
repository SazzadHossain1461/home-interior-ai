import os

class Settings:
    POSTGRES_USER = os.getenv('POSTGRES_USER')
    POSTGRES_PASSWORD = os.getenv('POSTGRES_PASSWORD')
    POSTGRES_DB = os.getenv('POSTGRES_DB')
    POSTGRES_HOST = os.getenv('POSTGRES_HOST', 'localhost')
    POSTGRES_PORT = int(os.getenv('POSTGRES_PORT', 5432))
    SECRET_KEY = os.getenv('FASTAPI_SECRET')
    FIREBASE_BUCKET_NAME = os.getenv('FIREBASE_BUCKET_NAME')
    FIREBASE_API_KEY = os.getenv('FIREBASE_API_KEY')

settings = Settings()
