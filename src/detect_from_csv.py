import pandas as pd
from utils.preprocessing import clean_csv

def detect_mitm(df):
    alerts = []

    # Example 1: Multiple MACs for same IP (ARP spoof)
    if 'Source' in df.columns and 'Destination' in df.columns:
        suspicious = df[df.duplicated(['Source', 'Destination'], keep=False)]
        if not suspicious.empty:
            alerts.append("Duplicate IP pair traffic found (possible spoofing).")

    # Example 2: Unusual port activity
    if 'Port' in df.columns:
        high_ports = df[df['Port'] > 1024]
        if len(high_ports) > 100:
            alerts.append("High number of non-standard ports in use.")

    # Example 3: Repeated ARP requests
    if 'Protocol' in df.columns:
        arp_reqs = df[df['Protocol'].str.contains('ARP', case=False, na=False)]
        if len(arp_reqs) > 50:
            alerts.append("Excessive ARP requests detected.")

    return alerts if alerts else ["No clear MITM signs detected."]

if __name__ == "__main__":
    filepath = "../data/flow.csv"
    df = clean_csv(filepath)
    results = detect_mitm(df)
    print("\n".join(results))
