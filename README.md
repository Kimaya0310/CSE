<<<<<<< HEAD
# CSE
github 14:26

=======
# MITM Detection — Direct CSV-based Detector (no ML)

This small utility analyzes a Wireshark-exported CSV (`flow.csv`) and applies simple, explainable heuristics to flag suspicious packets/flows (no machine learning).

## Files
- `data/processed/flow.csv`  — your Wireshark export (input)
- `src/utils/preprocessing.py` — CSV loader & sanitizer
- `src/detect_from_csv.py` — detection script (per-packet + per-flow outputs)
- `data/processed/flow_detected.csv` — generated per-packet results
- `data/processed/flow_summary.csv` — generated per-flow summary
- `requirements.txt` — minimal dependencies

## Detection Rules (implemented)
- `malformed` in `Info` → suspicious
- Packet length z-score ≥ 3 → suspicious (global outlier)
- Packet burst: inter-arrival time < 0.001s for the same (src,dst,protocol) → suspicious
- Repeated identical `Info` over same flow (>=10 times) → suspicious
- Protocol mismatch heuristic per source-destination pair → suspicious

## How to run
1. Ensure `flow.csv` is at `data/processed/flow.csv` (or pass a path).
2. Create virtual environment and install:
   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
>>>>>>> 6d82af3 (Initial commit)
