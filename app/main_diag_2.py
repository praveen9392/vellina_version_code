from fastapi import FastAPI
from app.api.routes import auth
from app.core.config import settings
app = FastAPI()
app.include_router(auth.router)

@app.get("/")
def read_root():
    return {"status": "auth_router_loaded"}
