# AI Daily Newsletter

Generate AI news reports from RSS + direct X scraping + AI curation.
Outputs Markdown reports in `output/`.

## One-click entry

- Double click `run_newsletter.bat`
  - It asks you to choose report mode: `daily` / `tri_daily` / `weekly`
  - Then it runs the full pipeline

## Quick start

1. Install dependencies:
   - `pip install -r requirements.txt`
2. Create local config:
   - `copy example.env .env`
3. Set your API key in `.env`:
   - `AI_API_KEY=...`
4. Run:
   - `run_newsletter.bat`

## Enable direct X scraping

Set in `.env`:

```env
ENABLE_X_SCRAPER=true
X_USERS=sama,karpathy,AnthropicAI,gdb
X_MAX_TWEETS_PER_USER=5
```

If this is your first time using X scraping, run:

- `setup_twitter_scraper.bat`

## Report modes

- `daily`: daily report (default 2-day window)
- `tri_daily`: every 3 days (default 3-day window)
- `weekly`: weekly report (default 7-day window)

## Common commands

- Interactive one-time run:
  - `python schedule_manager.py run-once`
- One-time run with fixed mode:
  - `python schedule_manager.py run-once --mode tri_daily --yes`
- Install weekly scheduled task:
  - `python schedule_manager.py install --mode weekly --time 09:00 --weekday MON --task-name AI-Newsletter-Weekly`
- Show scheduled task:
  - `python schedule_manager.py show --task-name AI-Newsletter-Weekly`

## Project layout

```text
./
- main.py
- schedule_manager.py
- run_newsletter.bat
- config/
- core/
- utils/
- output/    # generated reports
- logs/      # run logs and debug files
- tests/     # test scripts
- scripts/   # helper scripts
- docs/
  - guides/   # usage guides
  - analysis/ # technical notes
  - archive/  # legacy docs
```

## Docs

- `docs/README.md`
- `docs/guides/`
- `docs/analysis/`
- `docs/archive/README_old.md`
