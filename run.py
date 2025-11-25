import sys
import asyncio
import argparse

# Fix for Windows asyncio subprocess issue with Playwright
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import uvicorn

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Sportsbook Odds Scraper API")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload (may cause issues on Windows)")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind to")
    args = parser.parse_args()
    
    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )
