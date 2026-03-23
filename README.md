# HypeSight 🚀

**Real-time Meme Coin Trend Predictor** — Reddit sentiment × CoinGecko market data, live.

> Impact Score = `VADER_Compound × log(Upvotes + 1)`

---

## Stack
| Layer | Tech |
|---|---|
| Frontend | Next.js 15 (App Router), Tailwind CSS, Recharts |
| Backend | Python 3.11+, FastAPI, Uvicorn |
| NLP | VADER Sentiment Analysis |
| Data | PRAW (Reddit), CoinGecko Free API |
| Database | Supabase (PostgreSQL + Realtime) |

---

## Quick Start

### 1. Supabase Setup
1. Create a project at [supabase.com](https://supabase.com)
2. Run `supabase_schema.sql` in your [SQL editor](https://supabase.com/dashboard/project/_/sql/new)
3. Enable Realtime on the `hype_data` table under Table Editor → Realtime

### 2. Reddit App
1. Go to [reddit.com/prefs/apps](https://www.reddit.com/prefs/apps) → Create App
2. Type: **script** | Redirect URI: `http://localhost:8080`
3. Copy Client ID and Secret

### 3. Backend

```bash
cd backend

# Copy and fill in credentials
cp ../.env.example .env

pip install -r requirements.txt
python -c "import nltk; nltk.download('vader_lexicon')"

uvicorn main:app --reload --port 8000
```

### 4. Frontend

```bash
cd frontend

# Fill in Supabase keys
# Edit .env.local → NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY

npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Worker status check |
| `GET` | `/api/coins` | Latest 200 rows from Supabase |
| `POST` | `/api/trigger` | Manually fire one scrape cycle |

---

## Tracked Coins
`$DOGE` `$PEPE` `$SHIB` `$BONK` `$WIF` `$FLOKI`

Add more in `backend/scraper.py` → `TRACKED_CASHTAGS` and `backend/coingecko.py` → `CASHTAG_TO_ID`.

---

## Architecture

```
Reddit (PRAW) ──► scraper.py ──► nlp.py (VADER Impact Score)
                                       │
CoinGecko API ─────────────────► coingecko.py
                                       │
                               worker.py (aggregates per cashtag)
                                       │
                            supabase_client.py ──► Supabase DB
                                                        │
                                              Realtime WebSocket
                                                        │
                                         Next.js (page.tsx) ──► UI
```
