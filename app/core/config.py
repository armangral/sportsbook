from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    APP_NAME: str = "Sportsbook Odds Scraper"
    DEBUG: bool = False
    
    # Browser settings
    BROWSER_HEADLESS: bool = True
    BROWSER_TIMEOUT: int = 30000  # 30 seconds
    
    # CORS
    ALLOWED_ORIGINS: List[str] = ["*"]
    
    # Scraping settings
    DEFAULT_WAIT_TIME: int = 5000  # 5 seconds
    MAX_RETRIES: int = 3
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
