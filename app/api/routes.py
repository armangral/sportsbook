from fastapi import APIRouter, HTTPException, Request, Depends
from typing import Optional

from app.schemas.odds import OddsRequest, OddsResponse
from app.services.browser import BrowserService
from app.services.scraper import OddsScraper


router = APIRouter()


def get_browser_service(request: Request) -> BrowserService:
    """Dependency to get browser service from app state."""
    return request.app.state.browser_service


@router.post("/odds", response_model=OddsResponse)
async def scrape_odds(
    odds_request: OddsRequest,
    browser_service: BrowserService = Depends(get_browser_service),
) -> OddsResponse:
    """
    Scrape odds from any sportsbook URL.
    
    - **url**: The sportsbook page URL to scrape
    - **wait_for_selector**: Optional CSS selector to wait for before scraping
    - **timeout**: Optional timeout in milliseconds (default: 30000)
    """
    try:
        scraper = OddsScraper(browser_service)
        odds_data = await scraper.scrape(
            url=str(odds_request.url),
            wait_for_selector=odds_request.wait_for_selector,
            timeout=odds_request.timeout,
        )
        
        return OddsResponse(
            success=True,
            url=str(odds_request.url),
            odds=odds_data,
            message="Successfully scraped odds data",
        )
        
    except TimeoutError as e:
        raise HTTPException(
            status_code=408,
            detail=f"Timeout while loading page: {str(e)}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error scraping odds: {str(e)}",
        )


@router.get("/odds")
async def scrape_odds_get(
    url: str,
    wait_for_selector: Optional[str] = None,
    timeout: Optional[int] = 30000,
    browser_service: BrowserService = Depends(get_browser_service),
) -> OddsResponse:
    """
    GET endpoint to scrape odds from any sportsbook URL.
    
    - **url**: The sportsbook page URL to scrape
    - **wait_for_selector**: Optional CSS selector to wait for before scraping
    - **timeout**: Optional timeout in milliseconds (default: 30000)
    """
    try:
        scraper = OddsScraper(browser_service)
        odds_data = await scraper.scrape(
            url=url,
            wait_for_selector=wait_for_selector,
            timeout=timeout,
        )
        
        return OddsResponse(
            success=True,
            url=url,
            odds=odds_data,
            message="Successfully scraped odds data",
        )
        
    except TimeoutError as e:
        raise HTTPException(
            status_code=408,
            detail=f"Timeout while loading page: {str(e)}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error scraping odds: {str(e)}",
        )
