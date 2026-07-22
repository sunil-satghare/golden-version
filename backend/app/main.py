from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router

app = FastAPI(
    title="Golden Version",
    description="Shift-left vulnerability resolution via curated golden packages in Artifactory",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api")


@app.get("/")
def root():
    return {
        "name": "Golden Version",
        "tagline": "Shift vulnerability resolution left — subscribe to continuously updated golden packages",
        "docs": "/docs",
        "api": "/api/health",
    }
