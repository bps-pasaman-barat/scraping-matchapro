# scraping-matcha

A small web-scraping project to collect business data and save it to `data_usaha.csv`.

Docs:

- [Installation](docs/INSTALLATION.md)
- [Usage](docs/USAGE.md)
- [Contributing](docs/CONTRIBUTING.md)

Quick start:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Files of interest:

- `main.py` — scraper entrypoint
- `requirements.txt` — Python dependencies
- `cookies.json` — optional cookies for authenticated scraping
- `data_usaha.csv` — output data file
