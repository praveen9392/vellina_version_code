import logging
from fastapi import FastAPI
from app.api.routes import admin, auth, client, employee, message
from app.core.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()
app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(employee.router)
app.include_router(client.router)
app.include_router(message.router)

@app.get("/")
def read_root():
    return {"status": "all_routers_loaded"}
