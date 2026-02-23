from fastapi import FastAPI
app = FastAPI()

@app.get("/")
def read_root():
    return {"status": "minimal_app_running"}

@app.get("/health")
def health():
    return {"status": "ok"}
