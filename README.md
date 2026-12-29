# App Category Analysis (Time-Restricted Visualization)

This project analyzes mobile app data to compare average ratings and total review counts across the top 10 app categories by number of installs.

The script generates the visualization between **3:00 PM and 5:00 PM IST**.

## Features
- Data cleaning and normalization
- Filtering based on rating, app size, and update month
- Category-level aggregation
- Grouped bars ordered by total installs, highest first
- Blue rating bars use the left axis (0–5). Orange review bars use the right axis. Hover over a bar to see its value.
- Time-based access restriction (IST)
- HTML output using Plotly

## Tech Stack
- Python
- Pandas
- Plotly
- pytz

## How to Run

Run these commands from the repository root so `main.py` can find `playstoredata.csv`.

```sh
python -m pip install -r requirements.txt
python main.py
```

Open the generated `app_category_analysis.html` in your browser. If the script reports restricted access, rerun it during the IST window to generate a fresh chart. An HTML file from an earlier run remains on disk until you replace or remove it.

## Check numeric aggregation

Run `python -m unittest discover -s tests -v` after installing `requirements.txt`. The regression fixture uses string-valued review counts, as occurs when a malformed CSV row forces the source column to object dtype. The expected category total is arithmetic addition (`100 + 200 = 300`), not string concatenation (`100200`).

The ranking test checks that both bar series show the ten categories with the most installs in descending order. The tests bypass chart-file writes and leave the 3–5 PM IST generation window unchanged.
