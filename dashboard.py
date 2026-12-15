from pathlib import Path
import sqlite3

import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
import pandas as pd

import config


def load_detections(db_path: Path) -> pd.DataFrame:
    """Load all rows from the detections table newest first."""
    if not db_path.exists():
        return pd.DataFrame(columns=["id", "timestamp", "label", "snapshot_path"])

    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(
            "SELECT id, timestamp, label, snapshot_path FROM detections ORDER BY id DESC",
            conn,
        )
    if not df.empty:
        df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def show_dashboard():
    """Render unknown detection charts and the 10 most recent detections."""
    df = load_detections(config.DB_PATH)
    if df.empty:
        print("No detections found in detections.db.")
        return

    unknown = df[df["label"] == "Unknown"]
    daily_counts = unknown["timestamp"].dt.date.value_counts().sort_index()
    hourly_counts = (
        unknown["timestamp"].dt.hour.value_counts().reindex(range(24), fill_value=0)
    )
    recent = df.head(10).copy()
    recent["timestamp"] = recent["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S")
    recent["snapshot_path"] = recent["snapshot_path"].fillna("")

    fig = plt.figure(figsize=(14, 8))
    fig.suptitle("Security Camera Detection Dashboard", fontsize=14, fontweight="bold")
    gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.1], hspace=0.38, wspace=0.25)

    # 1. Unknown detections per day
    ax_day = fig.add_subplot(gs[0, 0])
    if daily_counts.empty:
        ax_day.text(0.5, 0.5, "No unknown detections", ha="center", va="center")
    else:
        ax_day.bar([str(d) for d in daily_counts.index], daily_counts.values, color="#d9534f")
        ax_day.tick_params(axis="x", rotation=25)
    ax_day.set_title("Unknown Detections per Day")
    ax_day.set_xlabel("Date")
    ax_day.set_ylabel("Count")
    ax_day.yaxis.set_major_locator(MaxNLocator(integer=True))

    # 2. Unknown detections per hour of the day
    ax_hour = fig.add_subplot(gs[0, 1])
    ax_hour.bar(hourly_counts.index, hourly_counts.values, color="#f0ad4e")
    ax_hour.set_title("Unknown Detections per Hour of the Day")
    ax_hour.set_xlabel("Hour (0-23)")
    ax_hour.set_ylabel("Count")
    ax_hour.set_xticks(range(24))
    ax_hour.yaxis.set_major_locator(MaxNLocator(integer=True))

    # 3. Table of 10 most recent detections
    ax_table = fig.add_subplot(gs[1, :])
    ax_table.axis("off")
    ax_table.set_title("10 Most Recent Detections", pad=10)

    table_data = recent[["id", "timestamp", "label", "snapshot_path"]].values.tolist()
    table = ax_table.table(
        cellText=table_data,
        colLabels=["ID", "Timestamp", "Label", "Snapshot Path"],
        colWidths=[0.06, 0.20, 0.12, 0.62],
        cellLoc="left",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 1.4)

    plt.show()


if __name__ == "__main__":
    show_dashboard()
