
#!/usr/bin/env python3
"""
QUASAR Coding Screener — Scrollable Multichannel Plot (EEG + ECG)

Usage:
  python plot_quasar.py --csv "<path to CSV>" --out "<output html path>"

Notes:
- Lines starting with '#' are ignored (metadata).
- EEG channels are plotted (µV) in the top panel.
- ECG (X1:LEOG, X2:REOG) and CM are plotted (mV) in the bottom panel.
- Interactive features: range slider, pan/zoom, legend-based channel toggling,
  quick group visibility buttons.
- Optional: unit toggle (µV↔mV) via dropdown.

Dependencies: pandas, plotly
"""
import argparse
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import sys

IGNORE_COL_PREFIXES = ["X3:"]
IGNORE_COLS_EXACT = {"Trigger","Time_Offset","ADC_Status","ADC_Sequence","Event","Comments"}

ECG_COLS = ["X1:LEOG","X2:REOG"]
CM_COL = "CM"

def load_quasar_csv(path: str) -> pd.DataFrame:
    # comment='#' will ignore lines starting with '#'
    df = pd.read_csv(path, comment='#', engine='python')
    # Normalize whitespace in column names
    df.columns = [c.strip() for c in df.columns]
    return df

def split_channels(df: pd.DataFrame):
    # Identify time column
    time_candidates = [c for c in df.columns if c.lower().startswith("time")]
    if not time_candidates:
        raise ValueError("No 'Time' column found.")
    time_col = time_candidates[0]

    # Filter out columns to ignore
    cols = []
    for c in df.columns:
        if c == time_col:
            cols.append(c); continue
        if c in IGNORE_COLS_EXACT:
            continue
        if any(c.startswith(pref) for pref in IGNORE_COL_PREFIXES):
            continue
        cols.append(c)

    df = df[cols]

    # Determine EEG vs ECG vs CM
    present_ecg = [c for c in ECG_COLS if c in df.columns]
    present_cm = [CM_COL] if CM_COL in df.columns else []

    # EEG are all numeric columns excluding time, ECG, CM, ignored
    eeg_cols = [c for c in df.columns if c not in [time_col] + present_ecg + present_cm]

    return time_col, eeg_cols, present_ecg, present_cm

def build_figure(df: pd.DataFrame, time_col: str, eeg_cols, ecg_cols, cm_cols):
    # Create two-row subplot: EEG (top), ECG+CM (bottom)
    fig = make_subplots(
        rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.06,
        row_heights=[0.65, 0.35],
        subplot_titles=(
            "EEG Channels (µV)",
            "ECG (mV) + CM (mV)"
        )
    )

    # Add EEG traces
    for col in eeg_cols:
        # EEG assumed in µV
        fig.add_trace(
            go.Scatter(
                x=df[time_col], y=df[col], name=col, mode="lines", hovertemplate=f"Time: %{{x}} s<br>{col}: %{{y:.2f}} µV<extra></extra>"
            ),
            row=1, col=1
        )

    # Add ECG traces (convert µV -> mV if values look like microvolts)
    # Heuristic: if median absolute value > 1e3, treat as µV and divide by 1000
    for col in ecg_cols:
        series = df[col]
        med = series.abs().median()
        if med > 1e3:
            y = series / 1000.0
            unit = "mV"
        else:
            y = series
            unit = "mV"  # already mV
        fig.add_trace(
            go.Scatter(
                x=df[time_col], y=y, name=col, mode="lines",
                hovertemplate=f"Time: %{{x}} s<br>{col}: %{{y:.3f}} {unit}<extra></extra>"
            ),
            row=2, col=1
        )

    # Add CM (also large amplitude; show in mV using same heuristic)
    for col in cm_cols:
        series = df[col]
        med = series.abs().median()
        if med > 1e3:
            y = series / 1000.0
        else:
            y = series
        fig.add_trace(
            go.Scatter(
                x=df[time_col], y=y, name=col, mode="lines",
                line=dict(dash="dot"),
                hovertemplate=f"Time: %{{x}} s<br>{col}: %{{y:.3f}} mV<extra></extra>"
            ),
            row=2, col=1
        )

    fig.update_xaxes(title_text="Time (s)", row=2, col=1, rangeslider=dict(visible=True))
    fig.update_yaxes(title_text="µV", row=1, col=1)
    fig.update_yaxes(title_text="mV", row=2, col=1)

    fig.update_layout(
        title="QUASAR EEG + ECG Viewer",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        margin=dict(t=60, l=60, r=20, b=40),
        updatemenus=[
            dict(
                type="buttons",
                direction="right",
                x=0, y=1.12, xanchor="left", yanchor="top",
                buttons=[
                    dict(label="Show All", method="update",
                         args=[{"visible": [True]*len(fig.data)}]),
                    dict(label="EEG Only", method="update",
                         args=[{"visible": [i < len(eeg_cols) for i in range(len(fig.data))]}]),
                    dict(label="ECG+CM Only", method="update",
                         args=[{"visible": [i >= len(eeg_cols) for i in range(len(fig.data))]}]),
                ]
            )
        ]
    )
    return fig

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", required=True, help="Path to CSV (EEG and ECG data).")
    parser.add_argument("--out", default="quasar_plot.html", help="Output HTML path.")
    args = parser.parse_args()

    df = load_quasar_csv(args.csv)
    time_col, eeg_cols, ecg_cols, cm_cols = split_channels(df)
    if len(eeg_cols) == 0 and len(ecg_cols) == 0 and len(cm_cols) == 0:
        raise ValueError("No channels detected. Check CSV columns.")
    fig = build_figure(df, time_col, eeg_cols, ecg_cols, cm_cols)

    fig.write_html(args.out, include_plotlyjs="cdn", full_html=True)
    print(f"Saved interactive plot to: {args.out}")
    print("Tip: Open the HTML in a browser, use the range slider at the bottom,")
    print("pan/zoom tools (top-right), and the legend to toggle channels.")

if __name__ == "__main__":
    main()
