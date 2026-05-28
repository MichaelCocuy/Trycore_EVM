from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.services.errors import NotFoundError


def install_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotFoundError)
    async def not_found_handler(_request: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"detail": str(exc)})
