#!/usr/bin/env python3
import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import argparse

def load_logs(folder: Path, start_time=None, end_time=None):
    records = []
    for file in folder.glob("*.ndjson"):
        with open(file, "r") as f:
            for line in f:
                event = json.loads(line)
                ts = pd.to_datetime(event.get("timestamp"))
                if start_time and ts < start_time:
                    continue
                if end_time and ts > end_time:
                    continue
                records.append({
                    "timestamp": ts,
                    "thread": event.get("thread_id", "main"),
                    "event": event.get("event"),
                    "details": event.get("details", "")
                })
    df = pd.DataFrame(records)
    if df.empty:
        raise ValueError("No events found in the given range/folder.")
    df.sort_values("timestamp", inplace=True)
    df["end_time"] = df["timestamp"] + pd.Timedelta(seconds=1)  # default 1s duration
    return df

def plot_timeline(df: pd.DataFrame):
    fig = px.timeline(
        df,
        x_start="timestamp",
        x_end="end_time",
        y="thread",
        color="thread",
        text="event",
        hover_data=["details"]
    )
    fig.update_yaxes(autorange="reversed")  # threads top-down
    fig.show()

def main():
    parser = argparse.ArgumentParser(description="NDJSON log timeline visualizer")
    parser.add_argument("--folder", type=str, default="./logs", help="Folder containing NDJSON logs")
    parser.add_argument("--start", type=str, help="Start timestamp (YYYY-MM-DD HH:MM:SS)")
    parser.add_argument("--end", type=str, help="End timestamp (YYYY-MM-DD HH:MM:SS)")
    args = parser.parse_args()

    folder = Path(args.folder)
    start_time = pd.to_datetime(args.start) if args.start else None
    end_time = pd.to_datetime(args.end) if args.end else None

    df = load_logs(folder, start_time, end_time)
    plot_timeline(df)

if __name__ == "__main__":
    main()
