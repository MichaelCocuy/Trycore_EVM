from fastapi import FastAPI

app = FastAPI(
    title="Trycore EVM API",
    description="API for managing projects and activities with Earned Value Management indicators.",
    version="0.1.0",
    docs_url="/api-docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}
