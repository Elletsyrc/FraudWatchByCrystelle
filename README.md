# Fraudwatch

A Flask dashboard that detects fraudulent card transactions in heavily imbalanced data
(0.8% fraud) and judges the model by precision and recall. All data is synthetic.

## Files
| File | Purpose |
|---|---|
| `app.py` | Website (routes, page and styling) |
| `model.py` | Random forest, threshold choice, metrics |
| `data.py` | Synthetic data and the sample CSV |
| `sample_transactions.csv` | 2,000 test rows, 16 frauds |

## Run it (Python 3.11 or newer recommended)
Open a terminal in the project folder.

    python -m venv .venv
    source .venv/bin/activate          # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    python app.py

Open http://127.0.0.1:5001. You see the landing page; open the dashboard and import a CSV.
Stop it with Ctrl+C. To test, import `sample_transactions.csv`. Charts need an internet connection (Plotly).
To recreate that file, run `python data.py`.

## Why 99% accuracy can be useless
With 8 frauds in 1,000 transactions, a "model" that approves everything is 99.2% accurate
and catches nothing: its recall is 0%.

- **Precision** = caught fraud / everything flagged. Low precision annoys honest customers.
- **Recall** = caught fraud / all fraud. Low recall loses money.
- **Threshold**: lowering it usually raises recall and costs precision.
- **F1** balances the two. **PR-AUC** summarizes them across all thresholds.

The data is split 60/20/20 (stratified). The suggested threshold is the best F1 on the
validation part; results are reported on the separate test part.

## CSV format
Required: `amount, hour, distance_km, txns_24h, merchant_risk, is_online`.
Optional: `is_fraud` (0 or 1) for precision and recall; `lat` and `lon` for the map.
`hour` is 0–23, `merchant_risk` is 0–1, `is_online` is 0 or 1. Limit: 20,000 rows, 2 MB.

## Put it on GitHub
1. On github.com choose **New repository**, name it `fraudwatch`, and leave
   "Add README", ".gitignore" and "License" unchecked (they're already here).
2. Replace `[Your Name]` in `LICENSE`.
3. In the project folder, with Git installed:

       git init
       git add .
       git commit -m "Add Fraudwatch"
       git branch -M main
       git remote add origin https://github.com/YOUR_USERNAME/fraudwatch.git
       git push -u origin main

GitHub asks you to sign in through the browser or with a personal access token,
not your account password. GitHub Pages can't run Flask; hosting needs a Python host.

## Licenses
This project uses the MIT License (see `LICENSE`): others may use, change and share it
if they keep the copyright notice. It comes with no warranty.

Dependencies keep their own licenses: Flask, pandas, NumPy and scikit-learn use
BSD-style licenses. The Figtree and Unbounded fonts (loaded from Google Fonts)
use the SIL Open Font License.

## Limits
A learning project, not a real fraud system. Synthetic results say nothing about
real-world performance. It runs locally, has no login, and shares one uploaded file
across all visitors, so don't expose it publicly or upload real card data.

## Charts and analysis
The dashboard stays blank until you import data, then draws 13 chart types. The analysis
text is rule-based (not AI): recall, precision, main signal and alert volume select the
wording, giving up to 750 combinations. Predictions are simple projections that assume
future data resembles the imported file. Sample locations are made up. Plotly.js is MIT licensed.
