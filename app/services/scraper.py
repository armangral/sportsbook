import json
from typing import Optional, List, Dict, Any
from datetime import datetime
from urllib.parse import urlparse

from app.services.browser import BrowserService
from app.schemas.odds import ScrapedOdds, Event, Market, Selection
from app.core.config import settings


class OddsScraper:
    """Generic odds scraper that works with any sportsbook."""
    
    # Common CSS selectors for odds elements across various sportsbooks
    ODDS_SELECTORS = [
        # Generic odds patterns
        "[class*='odds']",
        "[class*='price']",
        "[class*='line']",
        "[class*='spread']",
        "[class*='moneyline']",
        "[class*='total']",
        "[class*='over']",
        "[class*='under']",
        "[data-testid*='odds']",
        "[data-testid*='price']",
        # Event/match containers
        "[class*='event']",
        "[class*='match']",
        "[class*='game']",
        "[class*='fixture']",
        "[class*='competition']",
        # Selection buttons
        "button[class*='bet']",
        "button[class*='selection']",
        "[class*='outcome']",
        "[class*='selection']",
    ]
    
    # Patterns for extracting odds values
    ODDS_PATTERNS = [
        r'[+-]?\d{3,4}',  # American odds: +150, -110
        r'\d+\.\d{1,2}',  # Decimal odds: 1.50, 2.25
        r'\d+/\d+',  # Fractional odds: 3/1, 11/10
    ]
    
    def __init__(self, browser_service: BrowserService):
        self.browser_service = browser_service
        
    async def scrape(
        self,
        url: str,
        wait_for_selector: Optional[str] = None,
        timeout: Optional[int] = None,
    ) -> ScrapedOdds:
        """
        Scrape odds from the given URL.
        
        Args:
            url: Sportsbook page URL
            wait_for_selector: Optional selector to wait for
            timeout: Timeout in milliseconds
            
        Returns:
            ScrapedOdds object with normalized data
        """
        timeout = timeout or settings.BROWSER_TIMEOUT
        context, page = await self.browser_service.get_page()
        
        try:
            # Navigate to the page
            await page.goto(url, wait_until="networkidle", timeout=timeout)
            
            # Wait for custom selector or default wait
            if wait_for_selector:
                await page.wait_for_selector(wait_for_selector, timeout=timeout)
            else:
                # Wait for common odds elements
                await self._wait_for_odds_elements(page, timeout)
            
            # Additional wait for dynamic content
            await page.wait_for_timeout(settings.DEFAULT_WAIT_TIME)
            
            # Extract odds data
            events = await self._extract_odds_data(page)
            
            # Get page metadata
            metadata = await self._extract_metadata(page, url)
            
            return ScrapedOdds(
                events=events,
                metadata=metadata,
                scraped_at=datetime.utcnow(),
            )
            
        finally:
            await context.close()
            
    async def _wait_for_odds_elements(self, page, timeout: int) -> None:
        """Wait for any odds-related elements to appear."""
        for selector in self.ODDS_SELECTORS[:5]:  # Try first 5 selectors
            try:
                await page.wait_for_selector(selector, timeout=5000)
                return
            except Exception:
                continue
                
    async def _extract_odds_data(self, page) -> List[Event]:
        """Extract odds data from the page using multiple strategies."""
        events = []
        
        # Strategy 1: Try to find structured data (JSON-LD, data attributes)
        structured_events = await self._extract_structured_data(page)
        if structured_events:
            events.extend(structured_events)
            
        # Strategy 2: Extract from DOM elements
        dom_events = await self._extract_from_dom(page)
        if dom_events:
            events.extend(dom_events)
            
        # Strategy 3: Extract from intercepted API responses (if any were captured)
        # This would require request interception setup
        
        return events
    
    async def _extract_structured_data(self, page) -> List[Event]:
        """Extract odds from structured data sources."""
        events = []
        
        # Try JSON-LD
        try:
            json_ld_data = await page.evaluate("""
                () => {
                    const scripts = document.querySelectorAll('script[type="application/ld+json"]');
                    return Array.from(scripts).map(s => {
                        try { return JSON.parse(s.textContent); }
                        catch { return null; }
                    }).filter(Boolean);
                }
            """)
            
            for data in json_ld_data:
                if isinstance(data, dict) and data.get("@type") == "SportsEvent":
                    events.append(self._parse_sports_event_ld(data))
        except Exception:
            pass
            
        # Try data attributes
        try:
            data_elements = await page.evaluate("""
                () => {
                    const elements = document.querySelectorAll('[data-event], [data-match], [data-odds]');
                    return Array.from(elements).map(el => ({
                        event: el.dataset.event,
                        match: el.dataset.match,
                        odds: el.dataset.odds,
                        html: el.outerHTML.substring(0, 500)
                    }));
                }
            """)
            
            for elem in data_elements:
                if elem.get("odds"):
                    try:
                        odds_data = json.loads(elem["odds"])
                        events.append(self._parse_data_attribute_odds(odds_data))
                    except Exception:
                        pass
        except Exception:
            pass
            
        return events
    
    async def _extract_from_dom(self, page) -> List[Event]:
        """Extract odds by analyzing DOM structure."""
        events = []
        
        # Generic extraction - find all potential event containers
        raw_data = await page.evaluate("""
            () => {
                const results = [];
                
                // Find elements containing odds patterns
                const allElements = document.querySelectorAll('*');
                const oddsRegex = /([+-]\\d{3,4}|\\d+\\.\\d{1,2}|\\d+\\/\\d+)/;
                
                const eventContainers = new Set();
                
                // Common event container selectors
                const containerSelectors = [
                    '[class*="event"]',
                    '[class*="match"]', 
                    '[class*="game"]',
                    '[class*="fixture"]',
                    '[class*="coupon"]',
                    '[class*="market"]',
                    'tr[class*=""]',
                    'li[class*=""]',
                    '[data-event-id]',
                    '[data-match-id]'
                ];
                
                for (const selector of containerSelectors) {
                    try {
                        const containers = document.querySelectorAll(selector);
                        containers.forEach(c => {
                            if (c.textContent && oddsRegex.test(c.textContent)) {
                                eventContainers.add(c);
                            }
                        });
                    } catch {}
                }
                
                eventContainers.forEach(container => {
                    // Extract text content and structure
                    const text = container.textContent.trim();
                    
                    // Find all numbers that look like odds
                    const oddsMatches = text.match(/([+-]\\d{3,4}|\\d+\\.\\d{1,2}|\\d+\\/\\d+)/g) || [];
                    
                    // Find team/player names (text before odds, capitalized words)
                    const namePattern = /([A-Z][a-zA-Z\\s]+(?:vs?\\.?|@|-)\\s*[A-Z][a-zA-Z\\s]+)/g;
                    const names = text.match(namePattern) || [];
                    
                    // Find time patterns
                    const timePattern = /(\\d{1,2}:\\d{2}\\s*(?:AM|PM)?|\\d{1,2}\\/\\d{1,2}(?:\\/\\d{2,4})?)/gi;
                    const times = text.match(timePattern) || [];
                    
                    if (oddsMatches.length > 0) {
                        results.push({
                            text: text.substring(0, 1000),
                            odds: oddsMatches,
                            names: names,
                            times: times,
                            className: container.className,
                            tagName: container.tagName
                        });
                    }
                });
                
                // Deduplicate by text similarity
                const seen = new Set();
                return results.filter(r => {
                    const key = r.odds.join(',');
                    if (seen.has(key)) return false;
                    seen.add(key);
                    return true;
                }).slice(0, 50); // Limit results
            }
        """)
        
        # Parse raw data into Event objects
        for item in raw_data:
            event = self._parse_raw_event_data(item)
            if event:
                events.append(event)
                
        return events
    
    def _parse_raw_event_data(self, data: Dict[str, Any]) -> Optional[Event]:
        """Parse raw extracted data into an Event object."""
        if not data.get("odds"):
            return None
            
        # Extract teams from names or text
        home_team = None
        away_team = None
        event_name = None
        
        if data.get("names"):
            name_text = data["names"][0]
            # Try to split by common separators
            for sep in [" vs ", " vs. ", " v ", " @ ", " - "]:
                if sep in name_text:
                    parts = name_text.split(sep)
                    if len(parts) >= 2:
                        away_team = parts[0].strip()
                        home_team = parts[1].strip()
                        event_name = name_text
                        break
        
        # Build selections from odds
        selections = []
        for i, odds_val in enumerate(data.get("odds", [])[:6]):  # Limit to 6 odds
            selections.append(Selection(
                name=f"Selection {i+1}",
                odds=odds_val,
                odds_decimal=self._convert_to_decimal(odds_val),
            ))
            
        # Create market
        markets = []
        if selections:
            # Try to categorize market type
            market_type = self._detect_market_type(data.get("text", ""), selections)
            markets.append(Market(
                market_type=market_type,
                selections=selections,
            ))
            
        return Event(
            home_team=home_team,
            away_team=away_team,
            event_name=event_name,
            start_time=data.get("times", [None])[0] if data.get("times") else None,
            markets=markets,
            raw_data=data,
        )
    
    def _detect_market_type(self, text: str, selections: List[Selection]) -> str:
        """Detect market type from context."""
        text_lower = text.lower()
        
        if "spread" in text_lower or "handicap" in text_lower:
            return "spread"
        elif "total" in text_lower or "over" in text_lower or "under" in text_lower:
            return "total"
        elif "moneyline" in text_lower or "winner" in text_lower or "to win" in text_lower:
            return "moneyline"
        elif "prop" in text_lower:
            return "prop"
        elif len(selections) == 2:
            return "moneyline"
        elif len(selections) == 3:
            return "1x2"
        else:
            return "unknown"
    
    def _convert_to_decimal(self, odds: str) -> Optional[float]:
        """Convert any odds format to decimal."""
        try:
            odds = odds.strip()
            
            # American odds (+150, -110)
            if odds.startswith('+') or odds.startswith('-'):
                american = int(odds)
                if american > 0:
                    return round(1 + (american / 100), 2)
                else:
                    return round(1 + (100 / abs(american)), 2)
                    
            # Fractional odds (3/1, 11/10)
            if '/' in odds:
                num, den = odds.split('/')
                return round(1 + (int(num) / int(den)), 2)
                
            # Decimal odds (1.50, 2.25)
            decimal = float(odds)
            if 1.0 <= decimal <= 100:  # Reasonable decimal odds range
                return round(decimal, 2)
                
        except (ValueError, ZeroDivisionError):
            pass
            
        return None
    
    def _parse_sports_event_ld(self, data: Dict) -> Event:
        """Parse JSON-LD SportsEvent schema."""
        return Event(
            event_name=data.get("name"),
            home_team=data.get("homeTeam", {}).get("name"),
            away_team=data.get("awayTeam", {}).get("name"),
            start_time=data.get("startDate"),
            sport=data.get("sport"),
            raw_data=data,
        )
    
    def _parse_data_attribute_odds(self, data: Any) -> Event:
        """Parse odds from data attribute JSON."""
        if isinstance(data, dict):
            return Event(
                event_name=data.get("name") or data.get("event_name"),
                raw_data=data,
            )
        return Event(raw_data={"value": data})
    
    async def _extract_metadata(self, page, url: str) -> Dict[str, Any]:
        """Extract metadata from the page."""
        parsed_url = urlparse(url)
        
        title = await page.title()
        
        return {
            "source": parsed_url.netloc,
            "page_title": title,
            "url": url,
            "extracted_at": datetime.utcnow().isoformat(),
        }
