
# IPL Cricket Data Analytics

An end-to-end Python data analytics pipeline that ingests external IPL match datasets (`ipl_match_data.csv`), performs automated data cleaning and validation, computes weighted batting and bowling metrics across multiple seasons (`2024–2026`), and generates high-resolution (`300 DPI`) analytical charts alongside a cleaned CSV report.

---

## Key Features

- **External Dataset Ingestion**: Dynamically loads external match records from `ipl_match_data.csv` with full Pandas display support (`display.max_rows = None`) so no player or match record is truncated.
- **Automated Data Cleaning & Validation**: Normalizes text formatting, enforces numeric data types, removes duplicate entries, clips invalid negative numbers, and ensures optional bowling columns (`Overs_Bowled`, `Runs_Conceded`) default safely to `0.0`.
- **True Weighted Batting Strike Rate**: Calculates overall tournament strike rate using $\frac{\sum \text{Runs}}{\sum \text{Balls}} \times 100$ alongside unweighted match averages to prevent short or zero-ball innings from distorting rankings.
- **Comprehensive Bowling Analytics**: Evaluates bowling performance using **Total Wickets**, **Wickets per Match**, **Economy Rate** ($\frac{\text{Runs Conceded}}{\text{Overs Bowled}}$), **Bowling Average** ($\frac{\text{Runs Conceded}}{\text{Wickets}}$), and **Bowling Strike Rate** ($\frac{\text{Overs Bowled} \times 6}{\text{Wickets}}$).
- **High-Resolution Visualizations (`300 DPI`)**: Exports 5 clean, annotated charts covering total runs, weighted strike rates, bowling economy/wickets, team wins, and season-over-season run shares.

---

## Tech Stack

- **Python 3.10+**
- **Pandas** — Data ingestion, cleaning, grouping, and multi-metric aggregation
- **NumPy** — Vectorized, division-by-zero safe calculations (`np.where`)
- **Matplotlib** — Publication-ready (`300 DPI`) bar, horizontal bar, and dual-axis charts

---

##  Project Structure

```text
ipl-cricket-data-analytics/
├── iplcricketdataanalysis.py      # Main step-by-step ETL, analytics & visualization script
├── ipl_match_data.csv             # External IPL dataset (30 innings, 10 players, 6 teams)
├── ipl_analysis_report.csv        # Cleaned and enriched output dataset with Strike & Economy rates
├── player_runs_chart.png          # Horizontal bar chart of total runs across all players
├── strike_rate_chart.png          # Horizontal bar chart of overall weighted strike rates
├── bowling_metrics_chart.png      # Dual-axis chart of total wickets & economy rate
├── team_wins_chart.png            # Bar chart of team win counts
├── season_comparison_chart.png    # Season-over-season total runs & percentage share chart
└── README.md                      # Project documentation
```

---

##  Data Cleaning & Preprocessing Steps

Before computing statistics, the pipeline executes a 4-stage cleaning and validation workflow (`STEP 2` & `STEP 3`):

1. **Text Normalization**: Strips extra leading/trailing whitespace and standardizes casing (`Player` and `Result` in Title Case, `Team` in UPPERCASE).
2. **Schema & Type Enforcement**: Verifies optional bowling columns (`Overs_Bowled`, `Runs_Conceded`), coerces all numeric columns with `pd.to_numeric(..., errors="coerce")`, and drops incomplete rows.
3. **Deduplication & Domain Validation**: Removes exact duplicate rows, resets DataFrame indexing, clips negative counts to `0`, and casts count fields to integers.
4. **Division-by-Zero Guards**: Uses `np.where` when computing match-level `Strike_Rate` (`0.0` when `Balls == 0`, such as specialist bowlers who did not bat) and `Economy_Rate` (`NaN` when `Overs_Bowled == 0`).

---

##  How to Run

### 1. Install Required Libraries
```bash
pip install pandas numpy matplotlib
```

### 2. Place Dataset & Run Script
Keep `ipl_match_data.csv` in the same directory as `iplcricketdataanalysis.py` (or update the path in `pd.read_csv(...)`) and run:
```bash
python iplcricketdataanalysis.py
```

### 3. Generated Outputs
Running the script prints all summary tables in the console and automatically saves:
- `ipl_analysis_report.csv`
- `player_runs_chart.png`
- `strike_rate_chart.png`
- `bowling_metrics_chart.png`
- `team_wins_chart.png`
- `season_comparison_chart.png`

---

## Key Analytical Results (`2024–2026` Dataset)

### Player Batting & All-Round Leaderboard
| Rank | Player | Matches | Total Runs | Total Balls | Weighted SR | Unweighted Mean SR | Wickets | Wins |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **Shubman Gill** | 3 | 257 | 144 | **178.47** | 176.87 | 0 | 2 |
| 2 | **Virat Kohli** | 3 | 248 | 159 | **155.97** | 156.58 | 0 | 3 |
| 3 | **Suryakumar Yadav** | 3 | 237 | 122 | **194.26** | 193.81 | 0 | 3 |
| 4 | **Heinrich Klaasen** | 3 | 218 | 108 | **201.85** | 198.01 | 0 | 2 |
| 5 | **Sunil Narine** | 3 | 191 | 95 | **201.05** | 197.98 | 7 | 3 |
| 6 | **Rohit Sharma** | 3 | 185 | 113 | **163.72** | 175.15 | 0 | 1 |
| 7 | **Ravindra Jadeja** | 3 | 144 | 97 | **148.45** | 147.46 | 6 | 2 |
| 8 | **Hardik Pandya** | 3 | 135 | 71 | **190.14** | 189.65 | 8 | 2 |
| 9 | **Rashid Khan** | 3 | 67 | 36 | **186.11** | 181.62 | 9 | 2 |
| 10 | **Jasprit Bumrah** | 3 | 4 | 2 | **200.00** | 66.67 | 12 | 3 |

### Bowling Metrics Summary
| Player | Matches | Overs Bowled | Runs Conceded | Total Wickets | Wickets/Match | Economy Rate | Bowling Avg | Bowling SR |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Jasprit Bumrah** | 3 | 12.0 | 62 | **12** | 4.00 | **5.17** | **5.17** | 6.00 |
| **Rashid Khan** | 3 | 12.0 | 78 | **9** | 3.00 | **6.50** | **8.67** | 8.00 |
| **Hardik Pandya** | 3 | 11.0 | 88 | **8** | 2.67 | **8.00** | **11.00** | 8.25 |
| **Sunil Narine** | 3 | 12.0 | 72 | **7** | 2.33 | **6.00** | **10.29** | 10.29 |
| **Ravindra Jadeja** | 3 | 12.0 | 77 | **6** | 2.00 | **6.42** | **12.83** | 12.00 |

### Team Performance & Season Comparison
- **Top Franchise by Wins & Runs**: **MI** led with **9 wins** (`75.0%` win rate), **561 runs**, and **20 wickets** across 12 recorded entries, followed by **GT** (4 wins, 324 runs) and **RCB** / **KKR** (`100%` win rate across 3 entries each).
- **Season Scoring Trends**: **2024** recorded the highest aggregate output with **647 runs (`38.4%`)**, followed by **2026** with **600 runs (`35.6%`)** and **2025** with **439 runs (`26.0%`)**.

---

##  Visualizations

### 1. Player Total Runs
![Player Total Runs](player_runs_chart.png)

### 2. Player Overall Weighted Strike Rate
![Player Strike Rate](strike_rate_chart.png)

### 3. Bowling Impact: Wickets & Economy Rate
![Bowling Metrics](bowling_metrics_chart.png)

### 4. Team Win Distribution
![Team Wins](team_wins_chart.png)

### 5. Season-over-Season Runs Comparison
![Season Comparison](season_comparison_chart.png)
