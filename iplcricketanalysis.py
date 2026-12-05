import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator

# Ensure pandas prints all rows and columns without "..." truncation
pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 1000)

# Global clean chart styling
plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "#F8FAFC",
    "axes.edgecolor": "#CBD5E1",
    "axes.grid": True,
    "grid.color": "#E2E8F0",
    "grid.linestyle": "--",
    "grid.alpha": 0.7,
    "font.family": "sans-serif",
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
})


# STEP 1 : LOAD EXTERNAL DATASET
df = pd.read_csv("ipl_match_data.csv")
print(f"Loaded {len(df)} raw records from ipl_match_data.csv")


# STEP 2 : DATA CLEANING & VALIDATION
# 2a. Normalize text formatting (strip extra spaces & standardize casing)
df["Player"] = df["Player"].astype(str).str.strip().str.title()
df["Team"] = df["Team"].astype(str).str.strip().str.upper()
df["Result"] = df["Result"].astype(str).str.strip().str.title()

# 2b. Ensure optional bowling columns exist even if a simpler CSV is loaded
for col in ["Overs_Bowled", "Runs_Conceded"]:
    if col not in df.columns:
        df[col] = 0.0

# 2c. Enforce numeric types and drop invalid/duplicate records
numeric_cols = ["Runs", "Balls", "Wickets", "Overs_Bowled", "Runs_Conceded", "Season"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df["Overs_Bowled"] = df["Overs_Bowled"].fillna(0.0)
df["Runs_Conceded"] = df["Runs_Conceded"].fillna(0)

initial_count = len(df)
df = df.dropna(subset=["Player", "Team", "Result", "Runs", "Balls", "Wickets", "Season"])
df = df.drop_duplicates().reset_index(drop=True)

# 2d. Clip negative values to 0 and cast integer columns cleanly
for col in ["Runs", "Balls", "Wickets", "Runs_Conceded", "Season"]:
    df[col] = df[col].clip(lower=0).astype(int)
df["Overs_Bowled"] = df["Overs_Bowled"].clip(lower=0.0).round(1)

print(f"Cleaned Dataset: {len(df)} valid records ({initial_count - len(df)} removed)\n")
print("========== CLEANED IPL DATA ==========\n")
print(df.to_string(index=False))


# STEP 3 : MATCH-LEVEL STRIKE RATE & ECONOMY RATE (DIVISION-BY-ZERO SAFE)
# Using np.where avoids NaN/ZeroDivisionError when a bowler faces 0 balls (e.g., Bumrah)
df["Strike_Rate"] = np.where(
    df["Balls"] > 0,
    np.round((df["Runs"] / df["Balls"]) * 100, 2),
    0.0,
)

df["Economy_Rate"] = np.where(
    df["Overs_Bowled"] > 0,
    np.round(df["Runs_Conceded"] / df["Overs_Bowled"], 2),
    np.nan,
)

print("\n========== MATCH-LEVEL STRIKE RATE & ECONOMY ==========\n")
print(df[["Player", "Team", "Season", "Runs", "Balls", "Strike_Rate", "Wickets", "Economy_Rate"]].to_string(index=False))


# STEP 4 : HIGHEST RUN SCORERS & TRUE WEIGHTED STRIKE RATE

player_stats = (
    df.groupby("Player")
    .agg(
        Matches=("Season", "count"),
        Total_Runs=("Runs", "sum"),
        Total_Balls=("Balls", "sum"),
        Unweighted_Mean_SR=("Strike_Rate", "mean"),
        Total_Wickets=("Wickets", "sum"),
        Overs_Bowled=("Overs_Bowled", "sum"),
        Runs_Conceded=("Runs_Conceded", "sum"),
        Wins=("Result", lambda s: (s == "Win").sum()),
    )
    .sort_values(by="Total_Runs", ascending=False)
)

# True Tournament Strike Rate = (Sum of Runs / Sum of Balls) * 100
player_stats["Weighted_Strike_Rate"] = np.where(
    player_stats["Total_Balls"] > 0,
    np.round((player_stats["Total_Runs"] / player_stats["Total_Balls"]) * 100, 2),
    0.0,
)
player_stats["Unweighted_Mean_SR"] = player_stats["Unweighted_Mean_SR"].round(2)
player_stats["Rank"] = range(1, len(player_stats) + 1)

print("\n========== TOP RUN SCORERS (ALL PLAYERS) ==========\n")
print(player_stats[["Total_Runs", "Total_Balls", "Weighted_Strike_Rate"]])


# STEP 5 : BEST STRIKE RATE LEADERBOARD (WEIGHTED VS. MATCH MEAN)
best_sr = player_stats.sort_values(by="Weighted_Strike_Rate", ascending=False)
print("\n========== BEST STRIKE RATE (WEIGHTED VS. MEAN) ==========\n")
print(best_sr[["Total_Runs", "Total_Balls", "Weighted_Strike_Rate", "Unweighted_Mean_SR"]])


# STEP 6 : BOWLING ANALYTICS (WICKETS, ECONOMY RATE, BOWLING AVERAGE & SR)

bowling_stats = player_stats[
    (player_stats["Total_Wickets"] > 0) | (player_stats["Overs_Bowled"] > 0)
][["Matches", "Overs_Bowled", "Runs_Conceded", "Total_Wickets"]].copy()

bowling_stats["Wickets_Per_Match"] = np.round(bowling_stats["Total_Wickets"] / bowling_stats["Matches"], 2)
bowling_stats["Economy_Rate"] = np.where(
    bowling_stats["Overs_Bowled"] > 0,
    np.round(bowling_stats["Runs_Conceded"] / bowling_stats["Overs_Bowled"], 2),
    np.nan,
)
bowling_stats["Bowling_Average"] = np.where(
    bowling_stats["Total_Wickets"] > 0,
    np.round(bowling_stats["Runs_Conceded"] / bowling_stats["Total_Wickets"], 2),
    np.nan,
)
bowling_stats["Bowling_SR"] = np.where(
    bowling_stats["Total_Wickets"] > 0,
    np.round((bowling_stats["Overs_Bowled"] * 6) / bowling_stats["Total_Wickets"], 2),
    np.nan,
)
bowling_stats = bowling_stats.sort_values(by=["Total_Wickets", "Economy_Rate"], ascending=[False, True])

print("\n========== BOWLING METRICS SUMMARY ==========\n")
print(bowling_stats)

# STEP 7 : TEAM PERFORMANCE & MATCH WIN ANALYSIS
team_stats = (
    df.groupby("Team")
    .agg(
        Total_Runs=("Runs", "sum"),
        Total_Wickets=("Wickets", "sum"),
        Matches=("Result", "count"),
        Wins=("Result", lambda s: (s == "Win").sum()),
    )
    .sort_values(by=["Wins", "Total_Runs"], ascending=False)
)
team_stats["Win_Rate_%"] = np.round((team_stats["Wins"] / team_stats["Matches"]) * 100, 1)

print("\n========== TEAM PERFORMANCE & WIN ANALYSIS ==========\n")
print(team_stats)

# STEP 8 : COMPLETE PLAYER RANKING LEADERBOARD
print("\n========== COMPLETE PLAYER RANKING (ALL 10 PLAYERS) ==========\n")
print(player_stats[["Rank", "Matches", "Total_Runs", "Total_Balls", "Weighted_Strike_Rate", "Total_Wickets", "Wins"]])


# STEP 9 : PLAYER TOTAL RUNS GRAPH (HORIZONTAL BAR SO ALL NAMES SHOW CLEARLY)

fig, ax = plt.subplots(figsize=(9.5, 5.5))
runs_sorted = player_stats["Total_Runs"].sort_values(ascending=True)
bars = ax.barh(runs_sorted.index, runs_sorted.values, color="#2563EB", height=0.6)
ax.set_title("Total Runs Scored by All Players", pad=12)
ax.set_xlabel("Total Runs")
ax.set_ylabel("Player")
ax.set_xlim(0, runs_sorted.max() * 1.15)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.set_axisbelow(True)

for bar in bars:
    w = bar.get_width()
    ax.annotate(
        f"{int(w)}",
        xy=(w, bar.get_y() + bar.get_height() / 2),
        xytext=(5, 0),
        textcoords="offset points",
        ha="left",
        va="center",
        fontweight="bold",
        fontsize=9.5,
    )

plt.tight_layout()
plt.savefig("player_runs_chart.png", dpi=300, bbox_inches="tight")
plt.show()


# STEP 10 : TEAM WIN ANALYSIS GRAPH

fig, ax = plt.subplots(figsize=(8.5, 5))
team_wins = team_stats["Wins"].sort_values(ascending=False)
team_colors = {"MI": "#0284C7", "GT": "#1E3A8A", "RCB": "#DC2626", "KKR": "#6D28D9", "SRH": "#EA580C", "CSK": "#EAB308"}
bar_colors = [team_colors.get(t, "#2563EB") for t in team_wins.index]
bars = ax.bar(team_wins.index, team_wins.values, color=bar_colors, width=0.5)
ax.set_title("Team Wins Across Recorded Matches", pad=12)
ax.set_xlabel("Team")
ax.set_ylabel("Number of Wins")
ax.yaxis.set_major_locator(MaxNLocator(integer=True))
ax.set_ylim(0, team_wins.max() + 1)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.set_axisbelow(True)

for bar in bars:
    h = bar.get_height()
    ax.annotate(
        f"{int(h)}",
        xy=(bar.get_x() + bar.get_width() / 2, h),
        xytext=(0, 4),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontweight="bold",
        fontsize=10,
    )

plt.tight_layout()
plt.savefig("team_wins_chart.png", dpi=300, bbox_inches="tight")
plt.show()


# STEP 11 : PLAYER WEIGHTED STRIKE RATE GRAPH (ALL PLAYERS)

fig, ax = plt.subplots(figsize=(9.5, 5.5))
sr_sorted = player_stats["Weighted_Strike_Rate"].sort_values(ascending=True)
bars = ax.barh(sr_sorted.index, sr_sorted.values, color="#0D9488", height=0.6)
avg_sr = sr_sorted.mean()
ax.axvline(avg_sr, color="#DC2626", linestyle="--", linewidth=1.3, label=f"Mean Weighted SR ({avg_sr:.1f})")
ax.set_title("Player Overall Weighted Strike Rate (All Players)", pad=28)
ax.set_xlabel("Weighted Strike Rate (Runs per 100 Balls)")
ax.set_ylabel("Player")
ax.set_xlim(0, sr_sorted.max() * 1.18)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.set_axisbelow(True)
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.01), frameon=True, facecolor="white")

for bar in bars:
    w = bar.get_width()
    ax.annotate(
        f"{w:.2f}",
        xy=(w, bar.get_y() + bar.get_height() / 2),
        xytext=(5, 0),
        textcoords="offset points",
        ha="left",
        va="center",
        fontweight="bold",
        fontsize=9.5,
    )

plt.tight_layout()
plt.savefig("strike_rate_chart.png", dpi=300, bbox_inches="tight")
plt.show()


# STEP 12 : SEASON COMPARISON

season_stats = (
    df.groupby("Season")
    .agg(
        Total_Runs=("Runs", "sum"),
        Total_Balls=("Balls", "sum"),
        Total_Wickets=("Wickets", "sum"),
    )
    .sort_index()
)
season_stats["Season_SR"] = np.round((season_stats["Total_Runs"] / season_stats["Total_Balls"]) * 100, 2)
season_stats["Run_Share_%"] = np.round((season_stats["Total_Runs"] / season_stats["Total_Runs"].sum()) * 100, 1)

print("\n========== SEASON COMPARISON ==========\n")
print(season_stats)

fig, ax = plt.subplots(figsize=(8, 5))
seasons = season_stats.index.astype(str)
runs = season_stats["Total_Runs"].values
shares = season_stats["Run_Share_%"].values
bars = ax.bar(seasons, runs, color=["#4F46E5", "#F97316", "#059669"], width=0.45)
ax.set_title("Season-over-Season Total Runs Comparison", pad=12)
ax.set_xlabel("IPL Season")
ax.set_ylabel("Total Runs")
ax.set_ylim(0, max(runs) * 1.18)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.set_axisbelow(True)

for bar, run_val, share_val in zip(bars, runs, shares):
    ax.annotate(
        f"{int(run_val)} runs ({share_val:.1f}%)",
        xy=(bar.get_x() + bar.get_width() / 2, run_val),
        xytext=(0, 5),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontweight="bold",
        fontsize=10,
    )

plt.tight_layout()
plt.savefig("season_comparison_chart.png", dpi=300, bbox_inches="tight")
plt.show()

# STEP 13 : BOWLING PERFORMANCE GRAPH (WICKETS & ECONOMY RATE)
if not bowling_stats.empty:
    fig, ax1 = plt.subplots(figsize=(9, 5.2))
    bowlers = bowling_stats.index
    wickets = bowling_stats["Total_Wickets"].values
    economy = bowling_stats["Economy_Rate"].fillna(0).values

    y1_max = max(wickets.max(), 1) + 1.8
    bars = ax1.bar(bowlers, wickets, color="#7C3AED", width=0.45, label="Total Wickets")
    ax1.set_title("Bowling Impact: Total Wickets & Economy Rate", pad=30)
    ax1.set_xlabel("Player")
    ax1.set_ylabel("Total Wickets", color="#7C3AED")
    ax1.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax1.set_ylim(0, y1_max)
    ax1.spines["top"].set_visible(False)
    ax1.set_axisbelow(True)

    for bar in bars:
        h = bar.get_height()
        ax1.annotate(
            f"{int(h)} wkts",
            xy=(bar.get_x() + bar.get_width() / 2, h),
            xytext=(0, 5),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontweight="bold",
            fontsize=10,
            color="#5B21B6",
        )

    ax2 = ax1.twinx()
    y2_max = max(economy.max(), 6) * 1.55
    ax2.plot(bowlers, economy, color="#EA580C", marker="o", linewidth=2.2, markersize=8, label="Economy Rate (Runs/Over)")
    ax2.set_ylabel("Economy Rate (Runs/Over)", color="#EA580C")
    ax2.set_ylim(0, y2_max)
    ax2.spines["top"].set_visible(False)

    for idx, (w_val, econ_val) in enumerate(zip(wickets, economy)):
        if econ_val > 0:
            norm_w = w_val / y1_max
            norm_e = econ_val / y2_max
            y_offset = 10 if norm_e >= norm_w else -16
            ax2.annotate(
                f"Econ: {econ_val:.2f}",
                xy=(idx, econ_val),
                xytext=(0, y_offset),
                textcoords="offset points",
                ha="center",
                va="top" if y_offset < 0 else "bottom",
                fontweight="bold",
                fontsize=8.5,
                color="#C2410C",
                bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor="#FDBA74", alpha=0.95),
            )

    handles1, labels1 = ax1.get_legend_handles_labels()
    handles2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(
        handles1 + handles2,
        labels1 + labels2,
        loc="lower center",
        bbox_to_anchor=(0.5, 1.01),
        ncol=2,
        frameon=True,
        facecolor="white",
        edgecolor="#CBD5E1",
        fontsize=9.5,
    )

    plt.tight_layout()
    plt.savefig("bowling_metrics_chart.png", dpi=300, bbox_inches="tight")
    plt.show()

# STEP 14 : SAVE CLEANED & ENRICHED REPORT
df.to_csv("ipl_analysis_report.csv", index=False)
print("\nIPL report saved as ipl_analysis_report.csv")

# STEP 15 : FINAL SUMMARY
print("\n========== FINAL SUMMARY ==========\n")
print("Project Name  : IPL Cricket Data Analytics")
print("Technology    : Python + Pandas + NumPy + Matplotlib")
print("Total Records :", len(df))
print("Total Players :", df["Player"].nunique())
print("Total Teams   :", df["Team"].nunique())
print("Charts Saved  : player_runs_chart.png, team_wins_chart.png,strike_rate_chart.png, season_comparison_chart.png, bowling_metrics_chart.png")
print("\nProject Completed Successfully")
