### Web3 Quant Trading Explorer 📊

An interactive data processing and visualization pipeline designed to analyze trader performance on Hyperliquid relative to broad market sentiment (Bitcoin Fear & Greed Index).

This tool goes beyond basic PnL calculation by computing advanced quantitative metrics (Profit Factor, Max Drawdown, Risk-to-Reward) and generating a production-grade interactive dashboard to uncover hidden trading archetypes

---

### Overview

The objective of this analysis is to identify how market sentiment impacts trader behavior and profitability. By correlating granular trade execution data with daily macro-sentiment classifications, this pipeline handles substantial volume, processing 211,224 historical trade executions (17 features) and correlating them against 2,644 days of macro market sentiment (5 features).

---

<img src = "/Results/Plot.png">
    
---

### Core Logic & Algorithms

This script relies on deterministic data transformations and aggregation techniques:

*1. Temporal Merging* : Standardizes timestamp formats across disparate datasets (IST to unified Date objects).
- Performs a Left Join to map every individual trade to the prevailing market sentiment of that specific day.

*2. Drawdown Computation (High-Water Mark Algorithm)* : Sorts executions chronologically per account.

- Calculates a running Cum_PnL (Cumulative Net Profit).

- Tracks the Peak_PnL (highest point the account has reached).

- Derives dynamic Drawdown by subtracting the current cumulative PnL from the all-time peak.

*3 Performance Vectorization* : 
- Utilizes pandas vectorized operations and lambda functions to isolate winning trades from losing trades.
- Computes the Profit Factor (∑ Gross Profit / ∑ Gross Loss) and Risk-to-Reward dynamically while handling zero-division edge cases via numpy.where.

---

### 🛠️ Libraries Used

This project leans on a lightweight, high-performance Python stack:

- pandas: For robust time-series manipulation, data merging, and grouped aggregations.

- numpy: For handling edge-case mathematical operations.

- plotly (graph_objects & subplots): For rendering the interactive, multi-panel HTML dashboard without needing a live web server.

---

### 💻 How to Run

1. Prerequisites
Ensure you have Python 3.8+ installed on your machine. You will need to install the required dependencies.
- Open your terminal and run: ```pip install pandas numpy plotly```

2. Project Structure

```
PrimeTrade/
├── Data/
│   ├── fear_greed_index.csv
│   └── historical_data.csv
├── .gitignore
├── .python-version
├── main.py
├── pyproject.toml
├── README.md
└── uv.lock
```

3. Execution
Navigate to the project folder in your terminal and execute the script: ```main.py```

4. View Results
The script will process the data and generate a new file in your directory named "Web3_quant_dashboard.html". Double-click this file to open it in your default web browser.
