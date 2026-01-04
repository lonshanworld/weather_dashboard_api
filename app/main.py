"""
Weather Dashboard API - Main Application Entry Point
Production-ready FastAPI application with MongoDB and WebSocket support.
"""
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import logging
from pathlib import Path

from app.core.config import settings
from app.db.mongodb import mongodb
from app.api.v1.router import api_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.
    Handles startup and shutdown events.
    """
    # Startup
    logger.info("Starting Weather Dashboard API...")
    try:
        await mongodb.connect()
        logger.info("MongoDB connection established")
        
        # Print accessible URLs
        print("\n" + "="*70)
        print("🌤️  Weather Dashboard API - Server Started Successfully!")
        print("="*70)
        print("\n📚 Documentation URLs:")
        print(f"   • Swagger UI:    http://localhost:8000/docs")
        print(f"   • ReDoc:         http://localhost:8000/redoc")
        print(f"   • Debug Console: http://localhost:8000/")
        print("\n🔗 API Endpoints:")
        print(f"   • Health Check:  http://localhost:8000/api/v1/health")
        print(f"   • Ingest Data:   http://localhost:8000/api/v1/sensor/ingest (POST)")
        print(f"   • Get Readings:  http://localhost:8000/api/v1/sensor/readings (GET)")
        print(f"   • WebSocket:     ws://localhost:8000/api/v1/live/ws")
        print("\n💡 Tip: Open http://localhost:8000/docs for interactive API testing")
        print("="*70 + "\n")
        
    except Exception as e:
        logger.error(f"Failed to connect to MongoDB: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Weather Dashboard API...")
    await mongodb.disconnect()
    logger.info("MongoDB connection closed")


# Initialize FastAPI application
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Production-ready Weather Dashboard API with real-time telemetry streaming",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix=settings.api_v1_prefix)


# Root endpoint with debug console
@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def root():
    """
    Root endpoint serving debug console HTML.
    """
    debug_console_path = Path(__file__).parent.parent / "debug_console.html"
    
    if debug_console_path.exists():
        with open(debug_console_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    
    return HTMLResponse(content="""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Weather Dashboard API</title>
</head>
<body>
    <h1>Weather Dashboard API</h1>
    <p>API is running. Visit <a href="/docs">/docs</a> for API documentation.</p>
</body>
</html>
""")


# Global exception handlers
@app.exception_handler(400)
async def bad_request_handler(request: Request, exc: Exception):
    """Handle 400 Bad Request errors."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "Bad Request",
            "message": str(exc),
            "path": str(request.url)
        }
    )


@app.exception_handler(404)
async def not_found_handler(request: Request, exc: Exception):
    """Handle 404 Not Found errors."""
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "error": "Not Found",
            "message": "The requested resource was not found",
            "path": str(request.url)
        }
    )


@app.exception_handler(500)
async def internal_server_error_handler(request: Request, exc: Exception):
    """Handle 500 Internal Server Error."""
    logger.error(f"Internal server error: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "Internal Server Error",
            "message": "An unexpected error occurred",
            "path": str(request.url)
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )
