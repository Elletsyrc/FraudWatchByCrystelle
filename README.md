<div align="center">

# Fraudwatch 

**Finding the fraud hiding in less than 1% of transactions**

![Python](https://img.shields.io/badge/Python-3.11%2B-2ee59d?style=for-the-badge&logo=python&logoColor=black)
![Flask](https://img.shields.io/badge/Flask-web_app-ff4d9d?style=for-the-badge&logo=flask&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-random_forest-000000?style=for-the-badge&logo=scikitlearn&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-ffffff?style=for-the-badge)

![Landing page](docs/landing.png)

</div>

##  Why accuracy misleads
With 0.8% fraud, approving everything scores **99.2% accuracy** and catches **nothing**.

| | Question it answers |
|---|---|
|  **Precision** | Of the alerts, how many were really fraud? |
|  **Recall** | Of all the fraud, how much was caught? |

On the sample file at the suggested threshold, the model catches **14 of 16 frauds with 1 false alarm**.

```mermaid
flowchart LR
    A[Import CSV]:::g --> B[Score each transaction]:::w --> C{At or above threshold?}:::p
    C -->|Yes| D[Flag]:::p
    C -->|No| E[Clear]:::g
    classDef g fill:#2ee59d,stroke:#000,color:#000
    classDef p fill:#ff4d9d,stroke:#000,color:#000
    classDef w fill:#fff,stroke:#000,color:#000
```

##  Screenshots
**Blank until you import data**
![Empty dashboard](docs/empty.png)

**Scores and written analysis**
![Analysis](docs/analysis.png)

<details>
<summary><b> Show all 13 charts</b></summary>

![Charts](docs/charts.png)
</details>

##  Run it
**Windows** (Command Prompt, in the project folder)

```bat
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

**Mac or Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
```

Open http://127.0.0.1:5001, go to the dashboard and import `sample_transactions.csv`.
Stop with Ctrl+C. Charts need an internet connection.

## 📁 Files
| File | Purpose |
|---|---|
| `app.py` | Pages, styling and charts |
| `model.py` | Random forest, metrics and analysis text |
| `data.py` | Synthetic data (`python data.py` rebuilds the sample) |
| `sample_transactions.csv` | 2,000 test rows, 16 frauds |
| `docs/` | README images |

**CSV columns:** `amount, hour, distance_km, txns_24h, merchant_risk, is_online`.
Optional: `is_fraud` (0 or 1) and `lat`, `lon`. Limit: 20,000 rows, 2 MB.

The analysis text follows fixed rules (not AI). Predictions assume future data
resembles the imported file.

##  Put it on GitHub
1. Put your name in `LICENSE`.
2. Create an empty repository named `fraudwatch` (no README, license or .gitignore).
3. With Git installed, run these in the project folder:

```bash
git init
git add .
git commit -m "Add Fraudwatch"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/fraudwatch.git
git push -u origin main
```

Sign in through the browser or with a personal access token. GitHub Pages can't run Flask.

## Interface

<img width="1366" height="768" alt="Screenshot (323)" src="https://github.com/user-attachments/assets/6e198dc1-ecae-4d2b-820f-41e8b4490258" />
<img width="1366" height="768" alt="Screenshot (322)" src="https://github.com/user-attachments/assets/3eddad6b-cb92-455d-8d24-48868bab4319" />
<img width="1366" height="768" alt="Screenshot (321)" src="https://github.com/user-attachments/assets/6e324005-ac86-4691-967a-20d5d34906a5" />
<img width="1366" height="768" alt="Screenshot (320)" src="https://github.com/user-attachments/assets/0f03732a-ade7-4c1a-ae34-b184752f769e" />
<img width="1366" height="768" alt="Screenshot (319)" src="https://github.com/user-attachments/assets/1f896c99-fd03-479f-a305-8d020f5153fd" />
<img width="1366" height="768" alt="Screenshot (318)" src="https://github.com/user-attachments/assets/a33abe25-1304-4959-a285-4d0652481623" />
<img width="1366" height="768" alt="Screenshot (317)" src="https://github.com/user-attachments/assets/0264051d-5afc-48de-85af-615e722c1e64" />


## Licenses
[MIT](LICENSE) for this project: reuse is allowed if the copyright notice is kept; no warranty.
Flask, pandas, NumPy and scikit-learn are BSD-style, Plotly.js is MIT,
and the Figtree and Unbounded fonts use the SIL Open Font License.

## Limits
A learning project on synthetic data with made-up locations. It has no login and shares one
uploaded file between visitors, so keep it local and never upload real card data.
