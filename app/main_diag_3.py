from fastapi import FastAPI
from app.api.routes import auth, admin
from app.core.config import settings
app = FastAPI()
app.include_router(auth.router)
app.include_router(admin.router)

@app.get("/")
def read_root():
    return {"status": "admin_router_loaded"}
