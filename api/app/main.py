from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.activities import router as activities_router
from app.api.v1.projects import router as projects_router
from app.core.config import settings
from app.core.exceptions import install_exception_handlers

app = FastAPI(
    title="Trycore EVM API",
    description="""Internal tool for project leads to register activities and view
real-time Earned Value Management indicators (PV, EV, CV, SV, CPI, SPI, EAC, VAC)
per activity and consolidated per project.""",
    version="1.0.0",
    contact={"name": "Striker", "email": "angel@attention.tech"},
    docs_url="/api-docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

install_exception_handlers(app)
app.include_router(projects_router)
app.include_router(activities_router)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
