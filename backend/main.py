from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes.growth import router as growth_router

app = FastAPI(title="PreVisit Backend", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Demo-friendly; tighten for production.
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(growth_router)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok"}
