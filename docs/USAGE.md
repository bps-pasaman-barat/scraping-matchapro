# Usage

Basic usage:

1. Activate your virtual environment (if you created one):

```bash
source .venv/bin/activate
```

2. Run the scraper:

```bash
python main.py
```

3. Output:

- The scraper writes `data_usaha.csv` in the project root.

Notes:

- If the scraper requires authenticated requests, ensure `cookies.json` contains valid cookies.
- Check `requirements.txt` for any optional dependencies.
