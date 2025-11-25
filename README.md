# 🏈 Sportsbook Odds Scraper API

A high-performance FastAPI service that uses Playwright to scrape odds from **any sportsbook page** and returns normalized JSON data.

## ✨ Features

- 🚀 **Fully Async** - Built with async/await throughout for maximum performance
- 🌐 **Universal Scraper** - Works with any sportsbook URL (OddsShark, ESPN, Covers, DraftKings, etc.)
- 📊 **Normalized Output** - Consistent JSON structure regardless of source
- 🔄 **Odds Conversion** - Automatic conversion between American, Decimal, and Fractional formats
- 🛡️ **Anti-Detection** - Stealth browser configuration to avoid bot detection
- ♻️ **Connection Pooling** - Efficient browser instance management with proper lifecycle
- 🪟 **Windows Compatible** - Properly handles Windows asyncio subprocess requirements

## 📁 Project Structure

```
sportsbook/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app with lifespan management
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py        # /odds endpoints (GET & POST)
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py        # Pydantic settings configuration
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── odds.py          # Request/Response Pydantic models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── browser.py       # Playwright browser service
│   │   └── scraper.py       # Generic odds scraping logic
│   └── utils/
│       ├── __init__.py
│       └── odds_converter.py # Odds format conversion utilities
├── pyproject.toml           # Project dependencies (uv/pip)
├── run.py                   # Server entry point
├── .env.example             # Environment variables template
├── .gitignore
└── README.md
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- [uv](https://github.com/astral-sh/uv) package manager (recommended) or pip

### Installation

1. **Clone and navigate to the project:**
   ```bash
   cd sportsbook
   ```

2. **Create a virtual environment with uv:**
   ```bash
   uv venv
   ```

3. **Activate the virtual environment:**
   ```powershell
   # Windows (PowerShell)
   .\.venv\Scripts\Activate.ps1
   
   # Windows (CMD)
   .venv\Scripts\activate.bat
   
   # Linux/macOS
   source .venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   uv pip install -e .
   ```

5. **Install Playwright browsers:**
   ```bash
   playwright install
   ```

6. **Copy environment file (optional):**
   ```bash
   cp .env.example .env
   ```

### Running the Server

```bash
python run.py
```

With custom options:
```bash
python run.py --host 127.0.0.1 --port 8080
```

The API will be available at `http://localhost:8000`

## 📖 API Documentation

Once running, access interactive docs at:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔌 API Endpoints

### POST /api/v1/odds

Scrape odds from any sportsbook URL.

**Request Body:**
```json
{
  "url": "https://www.oddsshark.com/nfl/odds",
  "wait_for_selector": ".op-matchup-wrapper",
  "timeout": 45000
}
```

### GET /api/v1/odds

Same functionality with query parameters.

**Example:**
```
GET /api/v1/odds?url=https://www.oddsshark.com/nfl/odds&timeout=45000
```

### GET /health

Health check endpoint.

**Response:**
```json
{"status": "healthy"}
```

## 🧪 Example URLs for Testing

| Site | Sport | URL |
|------|-------|-----|
| OddsShark | NFL | `https://www.oddsshark.com/nfl/odds` |
| OddsShark | NBA | `https://www.oddsshark.com/nba/odds` |
| OddsShark | NHL | `https://www.oddsshark.com/nhl/odds` |
| ESPN | NFL | `https://www.espn.com/nfl/odds` |
| Covers | NFL | `https://www.covers.com/sport/football/nfl/odds` |
| Vegas Insider | NFL | `https://www.vegasinsider.com/nfl/odds/las-vegas/` |

## 📋 Sample Response

```json
{
  "success": true,
  "url": "https://www.oddsshark.com/nfl/odds",
  "odds": {
    "events": [
      {
        "event_id": null,
        "sport": null,
        "league": null,
        "home_team": "Kansas City Chiefs",
        "away_team": "Las Vegas Raiders",
        "event_name": "Las Vegas Raiders vs Kansas City Chiefs",
        "start_time": "1:00 PM",
        "markets": [
          {
            "market_type": "moneyline",
            "selections": [
              {
                "name": "Selection 1",
                "odds": "-350",
                "odds_decimal": 1.29,
                "line": null
              },
              {
                "name": "Selection 2",
                "odds": "+275",
                "odds_decimal": 3.75,
                "line": null
              }
            ]
          }
        ],
        "raw_data": {...}
      }
    ],
    "metadata": {
      "source": "www.oddsshark.com",
      "page_title": "NFL Odds - Football Betting Lines",
      "url": "https://www.oddsshark.com/nfl/odds",
      "extracted_at": "2025-11-26T12:30:00.000000"
    },
    "scraped_at": "2025-11-26T12:30:00.000000"
  },
  "message": "Successfully scraped odds data"
}
```

## ⚙️ Configuration

Environment variables (set in `.env` file):

| Variable | Description | Default |
|----------|-------------|---------|
| `APP_NAME` | Application name | Sportsbook Odds Scraper |
| `DEBUG` | Debug mode | false |
| `BROWSER_HEADLESS` | Run browser in headless mode | true |
| `BROWSER_TIMEOUT` | Default browser timeout (ms) | 30000 |
| `DEFAULT_WAIT_TIME` | Wait time after page load (ms) | 5000 |
| `MAX_RETRIES` | Max retry attempts | 3 |
| `ALLOWED_ORIGINS` | CORS allowed origins | ["*"] |

## 🔧 How It Works

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   Request   │────▶│  FastAPI    │────▶│  Playwright │────▶│  Sportsbook │
│   /odds     │     │  Router     │     │  Browser    │     │   Website   │
└─────────────┘     └─────────────┘     └─────────────┘     └─────────────┘
                           │                   │
                           ▼                   ▼
                    ┌─────────────┐     ┌─────────────┐
                    │  Scraper    │◀────│   Page      │
                    │  Service    │     │   Content   │
                    └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │ Normalized  │
                    │ JSON Output │
                    └─────────────┘
```

1. **Browser Management**: Singleton browser instance managed via FastAPI lifespan
2. **Page Navigation**: Fresh browser context per request with stealth configurations
3. **Data Extraction**: Multiple strategies:
   - JSON-LD structured data
   - Data attributes parsing
   - DOM element analysis with pattern matching
4. **Normalization**: All data normalized to consistent schema
5. **Odds Conversion**: Automatic conversion to decimal format

## 🛡️ Anti-Detection Features

- Custom user agent mimicking real Chrome browser
- WebDriver property masking
- Realistic viewport and locale settings
- Plugin and language spoofing

## ⚠️ Important Notes

- This tool is for **educational purposes** only
- Always respect website terms of service and robots.txt
- Some sportsbooks may require authentication or have additional anti-bot measures
- Rate limit your requests to avoid IP blocks
- For best results, provide a `wait_for_selector` specific to the target site

## 🐛 Troubleshooting

### Windows: NotImplementedError with asyncio

The application automatically sets `WindowsProactorEventLoopPolicy` for Windows compatibility with Playwright.

### Playwright browsers not found

Run:
```bash
playwright install
```

### Connection refused on port 8000

Check if another process is using the port:
```powershell
Get-NetTCPConnection -LocalPort 8000
```

## 📄 License

MIT License - see LICENSE file for details.

---

**Built with ❤️ using FastAPI + Playwright**
