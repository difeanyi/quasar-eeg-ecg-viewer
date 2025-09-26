
# QUASAR EEG + ECG Viewer

Interactive, scrollable multi-channel time series viewer for the provided EEG + ECG dataset.

## How to Run

1. **Install deps (recommended: venv):**
   ```bash
   pip install -r requirements.txt
   ```

2. **Generate the interactive plot HTML:**
   ```bash
   python plot_quasar.py --csv "/mnt/data/EEG and ECG data_02_raw.csv" --out "quasar_plot.html"
   ```

3. **Open `quasar_plot.html` in your browser.** Use the bottom range slider, zoom/pan tools, and click the legend to toggle channels.

## Design Choices

- **Two-panel layout:** EEG (µV) on top, ECG (mV) + CM on bottom. This keeps EEG visible while ECG/CM use a larger scale.
- **Unit handling:** ECG and CM are auto-scaled to mV if their median magnitude looks like µV (heuristic). EEG remains in µV.
- **Interactivity:** Plotly range slider, pan/zoom, hover, legend toggling. Quick buttons to show *All*, *EEG only*, or *ECG+CM only*.
- **CSV parsing:** Lines starting with `#` are ignored. Columns `Trigger, Time_Offset, ADC_Status, ADC_Sequence, Event, Comments` and any `X3:` prefixed columns are excluded. Remaining numeric columns aside from `Time` are assumed EEG unless named as ECG or CM.

## Files

- `plot_quasar.py` – main script to load CSV and produce an interactive HTML.
- `quasar_plot.html` – generated interactive viewer.
- `requirements.txt` – dependencies.
- `README.md` – this file.

## Future Work (if given more time)
- Channel pickers (multi-select checklist UI) instead of legend-only toggling.
- Per-channel normalization/z-score and bandpass filters for EEG.
- Bookmark/export of selected time windows and PNG exports.
- Small Dash/Streamlit wrapper for live controls and screenshots.

## AI Assistance Disclosure
- Implemented with assistance from an AI coding partner for boilerplate and documentation polish; all logic and choices were verified and tested locally with the provided CSV.

