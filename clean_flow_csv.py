# scripts/clean_flow_csv.py
import pandas as pd
from pathlib import Path

INPUT = Path("data/processed/flow.csv")
OUTPUT = Path("data/processed/flow_clean.csv")

def clean_csv(input_path: Path, output_path: Path):
    # Read CSV robustly: handles BOM and quoted fields
    try:
        df = pd.read_csv(input_path, encoding="utf-8-sig", dtype=str)
    except Exception:
        df = pd.read_csv(input_path, dtype=str, engine="python")

    # Step 1: strip whitespace from column names and remove surrounding quotes
    new_cols = []
    for c in df.columns:
        c2 = str(c).strip()
        if c2.startswith('"') and c2.endswith('"'):
            c2 = c2[1:-1]
        c2 = c2.strip()
        new_cols.append(c2)
    df.columns = new_cols

    # Step 2: remove quotes around string fields and strip
    for col in df.columns:
        df[col] = df[col].astype(str).apply(lambda x: x.strip().strip('"').strip("'"))

    # Step 3: canonicalize column names (lowercase keys) but keep originals as well
    # We'll create canonical columns we'll use later: time, source, destination, protocol, length, info
    colmap = {c.lower(): c for c in df.columns}
    def find_col(keys):
        for k in keys:
            if k in colmap:
                return colmap[k]
        return None

    time_col = find_col(["time","frame.time_epoch","frame.time","no.time"])
    src_col  = find_col(["source","src","srcaddr"])
    dst_col  = find_col(["destination","dst","dstaddr"])
    proto_col= find_col(["protocol","proto"])
    len_col  = find_col(["length","len","frame.len","frame.length"])
    info_col = find_col(["info","description"])

    # Step 4: if essential columns not found, try fuzzy matching by partial contains
    if time_col is None:
        for c in df.columns:
            if "time" in c.lower():
                time_col = c; break
    if src_col is None:
        for c in df.columns:
            if "src" in c.lower() and "addr" not in c.lower() or "source" in c.lower():
                src_col = c; break
    if dst_col is None:
        for c in df.columns:
            if ("dst" in c.lower() or "dest" in c.lower() or "destination" in c.lower()):
                dst_col = c; break
    if proto_col is None:
        for c in df.columns:
            if "protocol" in c.lower() or c.lower() in ("rtcp","tcp","udp","icmp"):
                proto_col = c; break
    if len_col is None:
        for c in df.columns:
            if "len" in c.lower() or "length" in c.lower():
                len_col = c; break
    if info_col is None:
        for c in df.columns:
            if "info" in c.lower() or "description" in c.lower():
                info_col = c; break

    # Build cleaned dataframe that contains canonical columns (fallback to original columns if not found)
    cleaned = pd.DataFrame()
    cleaned["time"] = df[time_col] if time_col in df.columns else ""
    cleaned["source"] = df[src_col] if src_col in df.columns else ""
    cleaned["destination"] = df[dst_col] if dst_col in df.columns else ""
    cleaned["protocol"] = df[proto_col] if proto_col in df.columns else ""
    cleaned["length"] = df[len_col] if len_col in df.columns else ""
    cleaned["info"] = df[info_col] if info_col in df.columns else ""

    # Convert time and length to numeric where possible
    cleaned["time"] = pd.to_numeric(cleaned["time"].str.replace(r'[^\d\.\-+]','', regex=True), errors="coerce")
    cleaned["length"] = pd.to_numeric(cleaned["length"].str.replace(r'[^\d\-]','', regex=True), errors="coerce").fillna(0).astype(int)

    # If time has NaNs, try to try using the original index or "No." column if present
    if cleaned["time"].isna().all() and "No." in df.columns:
        cleaned["time"] = pd.to_numeric(df["No."], errors="coerce").fillna(0)

    # Save cleaned CSV
    output_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(output_path, index=False)
    print(f"Saved cleaned CSV to: {output_path}")
    print("Columns in cleaned file:", list(cleaned.columns))
    print("Sample rows:")
    print(cleaned.head().to_string(index=False))

if __name__ == "__main__":
    clean_csv(INPUT, OUTPUT)
