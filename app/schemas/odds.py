from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class OddsFormat(str, Enum):
    AMERICAN = "american"
    DECIMAL = "decimal"
    FRACTIONAL = "fractional"


class OddsRequest(BaseModel):
    url: HttpUrl = Field(..., description="URL of the sportsbook page to scrape")
    wait_for_selector: Optional[str] = Field(
        None, 
        description="CSS selector to wait for before scraping"
    )
    timeout: Optional[int] = Field(
        30000, 
        description="Timeout in milliseconds",
        ge=1000,
        le=120000
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "url": "https://example-sportsbook.com/nfl",
                "wait_for_selector": ".odds-container",
                "timeout": 30000
            }
        }


class Selection(BaseModel):
    name: str = Field(..., description="Selection name (team, player, outcome)")
    odds: str = Field(..., description="Odds value as displayed")
    odds_decimal: Optional[float] = Field(None, description="Normalized decimal odds")
    line: Optional[str] = Field(None, description="Spread/handicap line if applicable")
    
    
class Market(BaseModel):
    market_type: str = Field(..., description="Type of market (moneyline, spread, total, etc.)")
    selections: List[Selection] = Field(default_factory=list)
    

class Event(BaseModel):
    event_id: Optional[str] = Field(None, description="Unique event identifier if available")
    sport: Optional[str] = Field(None, description="Sport type")
    league: Optional[str] = Field(None, description="League/competition name")
    home_team: Optional[str] = Field(None, description="Home team name")
    away_team: Optional[str] = Field(None, description="Away team name")
    event_name: Optional[str] = Field(None, description="Full event name")
    start_time: Optional[str] = Field(None, description="Event start time")
    markets: List[Market] = Field(default_factory=list)
    raw_data: Optional[Dict[str, Any]] = Field(None, description="Raw extracted data")


class ScrapedOdds(BaseModel):
    events: List[Event] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    scraped_at: datetime = Field(default_factory=datetime.utcnow)


class OddsResponse(BaseModel):
    success: bool
    url: str
    odds: ScrapedOdds
    message: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "url": "https://example-sportsbook.com/nfl",
                "odds": {
                    "events": [
                        {
                            "event_name": "Team A vs Team B",
                            "home_team": "Team A",
                            "away_team": "Team B",
                            "markets": [
                                {
                                    "market_type": "moneyline",
                                    "selections": [
                                        {"name": "Team A", "odds": "-150", "odds_decimal": 1.67},
                                        {"name": "Team B", "odds": "+130", "odds_decimal": 2.30}
                                    ]
                                }
                            ]
                        }
                    ],
                    "metadata": {"source": "example-sportsbook.com"},
                    "scraped_at": "2024-01-15T10:30:00Z"
                },
                "message": "Successfully scraped odds data"
            }
        }
