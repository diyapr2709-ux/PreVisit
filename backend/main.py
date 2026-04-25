from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.api.routes.growth import router as growth_router
from backend.api.routes.session import router as session_router
from backend.api.routes.therapist import router as therapist_router

app = FastAPI(title="PreVisit API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(session_router, prefix="/session", tags=["session"])
app.include_router(therapist_router, prefix="/therapist", tags=["therapist"])
app.include_router(growth_router)


@app.get("/health")
async def health():
    return {"status": "ok"}
