from fastapi import FastAPI


def register_health_endpoints(app: FastAPI) -> None:
    @app.get("/health", tags=["Health"])
    async def health_check():
        return {
            "status": "healthy",
            "service": "acd-backend",
        }
