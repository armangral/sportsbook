import sys
import asyncio

# Fix for Windows asyncio subprocess issue with Playwright
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api.routes import router
from app.core.config import settings
from app.services.browser import BrowserService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage browser lifecycle."""
    browser_service = BrowserService()
    await browser_service.start()
    app.state.browser_service = browser_service
    yield
    await browser_service.stop()


app = FastAPI(
    title=settings.APP_NAME,
    description="API for scraping odds from any sportsbook",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
