from fastapi import FastAPI

app = FastAPI(title="Sistema ERP API")


@app.get("/health")
def health():
    return {"status": "ok"}