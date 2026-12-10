# 📊 Executive BI Dashboard

Interactive Streamlit dashboard for analysing **Superstore** retail sales across regions, categories, customer segments and shipping modes.

🔗 **Live app:** `PASTE-YOUR-STREAMLIT-URL-HERE`

## Screenshots

| Desktop | Mobile |
|---|---|
| ![desktop](screenshots/desktop.png) | ![mobile](screenshots/mobile.png) |

## Dataset

- **Source:** Superstore Sales dataset from [Kaggle](https://www.kaggle.com/) (`train.csv`), saved as `data/superstore_sales.csv`
- **Size:** 9,800 order lines, 4,922 orders, 793 customers, US market, Jan 2015 – Dec 2018
- **Cleaning (in `load_data`):** parsed `dd/mm/yyyy` dates, removed duplicate rows, filled 11 missing postal codes, derived `ship_days` and `month`
- The dataset has no profit or discount columns, so the analysis focuses on sales, orders, customers and shipping speed.

## Features

- **5 sidebar filters** (date range, region, category, segment, ship mode) with an empty-state warning
- **5 KPI cards** with deltas vs the previous period of equal length (shipping days vs a 4-day target)
- **6 interactive Plotly charts:** monthly trend with 3-month average, region × category comparison, volume vs ticket-size relationship, drill-down sunburst, top states, ship-mode mix
- **Automated insight callout** that rewrites itself when the filters change
- **Filtered CSV download**
- Data loaded with a relative path and `@st.cache_data`

## Run locally

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Project structure

```
├── app.py
├── data/superstore_sales.csv
├── requirements.txt
├── .gitignore
├── .streamlit/config.toml   # custom dark theme
├── screenshots/
└── README.md
```

## Business recommendations

1. **Launch a recovery plan for the Central region.** In 2018, Central sales fell **2.8%** while West grew **36%**, South **31%** and East **18%**. Central had grown 42% in 2017, so the stall is recent. Review stock availability, sales coverage and pricing there, and set a growth target in line with the other regions.
2. **Plan stock, staffing and campaigns around seasonality.** November and December alone bring about **30%** of annual sales (Q4 is 38.5%), and September is a smaller peak at 13%. January and February together bring only about 7%. Build inventory before September, and run promotions in January–February to even out demand.
3. **Protect top customers and lift order value.** The top 10% of customers (79 of 793) generate about **31%** of sales, and 2018 orders grew 28% while average order value fell about 6%. Create a loyalty programme for top accounts and bundle products (for example Technology with Furniture) to raise basket size.

## Tech stack

Python · Streamlit · Plotly · Pandas · NumPy
