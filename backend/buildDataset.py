"""
NetPrint - Phase 2: Feature Extraction
========================================
Reads every pcap in dataset/category/ folders,
runs Extract.FeatureExtraction() on each one,
and saves a flat CSV ready for ML training.

Output: dataset/features.csv

Usage:
    cd backend
    python build_dataset.py

    # Preview without saving
    python build_dataset.py --dry-run

    # Show CSV summary after building
    python build_dataset.py --summary
"""

import os
import csv
import sys
import argparse

from extract import Extract

# ───────────────────────────────────────────────────────────────
#  CONFIG
# ───────────────────────────────────────────────────────────────

DATASET_DIR  = "dataset"
OUTPUT_CSV   = os.path.join(DATASET_DIR, "features.csv")

# Categories must match your folder names
CATEGORIES = ["streaming", "social_media", "shopping", "news", "gaming"]

# CSV columns — order matters for readability
CSV_COLUMNS = [
    "filename",
    "label",
    "totalPackets",
    "totalBytesTransferred",
    "meanPktSize",
    "minPktSize",
    "maxPktSize",
    "uniqueDestIPs",
    "dnsQueryCount",
    "packets_per_ip",
    "mean_iat",
    "iat_std",
    "pct_HTTPS",
    "pct_HTTP",
    "pct_TCP",
    "pct_UDP",
    "pct_DNS",
    "pct_ICMP",
    "pct_ARP",
    "bytesPerSecond",
]


# ───────────────────────────────────────────────────────────────
#  FLATTEN FEATURES → CSV ROW
# ───────────────────────────────────────────────────────────────

def flatten(features, filename, label):
    """
    Convert Extract.FeatureExtraction() output dict into a flat
    CSV row dict matching CSV_COLUMNS.
    """
    proto = features["protocolsPercentages"]
    iats  = features["interArrivalTimes"]

    # Bytes per second — total bytes / total IAT duration
    # If only 1 packet there are no IATs so fall back to 0
    duration = sum(iats) if iats else 0
    bytes_per_sec = round(features["totalBytesTransferred"] / duration, 2) if duration > 0 else 0

    return {
        "filename"             : filename,
        "label"                : label,
        "totalPackets"         : features["totalPackets"],
        "totalBytesTransferred": features["totalBytesTransferred"],
        "meanPktSize"          : features["meanPtkSzie"],      # keep your spelling
        "minPktSize"           : features["minPtkSzie"],
        "maxPktSize"           : features["maxPtkSzie"],
        "uniqueDestIPs"        : len(features["uniqueDestIPAddr"]),
        "dnsQueryCount"        : len(features["DNSQuery"]),
        "packets_per_ip"       : features["packets_per_ip"],
        "mean_iat"             : features["mean_iat"],
        "iat_std"              : features["iat_std"],
        "pct_HTTPS"            : proto.get("HTTPS", 0),
        "pct_HTTP"             : proto.get("HTTP",  0),
        "pct_TCP"              : proto.get("TCP",   0),
        "pct_UDP"              : proto.get("UDP",   0),
        "pct_DNS"              : proto.get("DNS",   0),
        "pct_ICMP"             : proto.get("ICMP",  0),
        "pct_ARP"              : proto.get("ARP",   0),
        "bytesPerSecond"       : bytes_per_sec,
    }


# ───────────────────────────────────────────────────────────────
#  MAIN BUILD LOGIC
# ───────────────────────────────────────────────────────────────

def build_csv(dry_run=False):
    extractor = Extract()
    rows      = []
    errors    = []

    total_files = 0
    for cat in CATEGORIES:
        folder = os.path.join(DATASET_DIR, cat)
        if os.path.exists(folder):
            total_files += len([f for f in os.listdir(folder) if f.endswith(".pcap")])

    print(f"[i] Found {total_files} pcap files across {len(CATEGORIES)} categories")
    print(f"[i] Output: {OUTPUT_CSV}")
    if dry_run:
        print("[i] DRY RUN — no file will be written\n")
    print("=" * 60)

    processed = 0

    for label in CATEGORIES:
        folder = os.path.join(DATASET_DIR, label)

        if not os.path.exists(folder):
            print(f"[!] Folder not found, skipping: {folder}")
            continue

        pcap_files = sorted([f for f in os.listdir(folder) if f.endswith(".pcap")])

        if not pcap_files:
            print(f"[!] No pcap files in {folder}")
            continue

        print(f"\n[►] {label.upper()}  ({len(pcap_files)} files)")

        for filename in pcap_files:
            pcap_path = os.path.join(folder, filename)
            processed += 1

            print(f"  [{processed:>3}/{total_files}] {filename} ...", end=" ", flush=True)

            try:
                features = extractor.FeatureExtraction(pcap_path)

                if features is None:
                    print("✗  empty pcap (skipped)")
                    errors.append((filename, "empty pcap"))
                    continue

                row = flatten(features, filename, label)
                rows.append(row)

                print(
                    f"✓  "
                    f"pkts={features['totalPackets']:<6} "
                    f"bytes={features['totalBytesTransferred']:<8} "
                    f"ips={len(features['uniqueDestIPAddr'])}"
                )

            except Exception as e:
                print(f"✗  ERROR: {e}")
                errors.append((filename, str(e)))

    # ── Write CSV ───────────────────────────────────────────
    print("\n" + "=" * 60)
    print(f"[i] Processed: {len(rows)} rows  |  Errors: {len(errors)}")

    if not dry_run and rows:
        os.makedirs(DATASET_DIR, exist_ok=True)
        with open(OUTPUT_CSV, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
        print(f"[✓] Saved: {OUTPUT_CSV}")
    elif dry_run:
        print("[i] Dry run complete — CSV not written")

    if errors:
        print(f"\n[!] {len(errors)} files had errors:")
        for fname, reason in errors:
            print(f"    {fname}: {reason}")

    return rows


# ───────────────────────────────────────────────────────────────
#  SUMMARY
# ───────────────────────────────────────────────────────────────

def print_summary():
    """Print per-label row counts and basic feature stats from CSV."""
    if not os.path.exists(OUTPUT_CSV):
        print(f"[!] CSV not found: {OUTPUT_CSV}")
        print("    Run: python build_dataset.py")
        return

    import collections
    label_counts = collections.Counter()
    total_rows   = 0

    with open(OUTPUT_CSV, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            label_counts[row["label"]] += 1
            total_rows += 1

    print(f"\n[Dataset Summary]  {OUTPUT_CSV}")
    print(f"Total rows: {total_rows}\n")
    print(f"  {'Label':<15} {'Rows':<8} {'Bar'}")
    print("  " + "-" * 40)
    for label in CATEGORIES:
        count = label_counts.get(label, 0)
        bar   = "█" * (count // 5)
        print(f"  {label:<15} {count:<8} {bar}")

    print(f"\n  Columns: {len(CSV_COLUMNS)}")
    print(f"  Features: {len(CSV_COLUMNS) - 2}  (excluding filename and label)")


# ───────────────────────────────────────────────────────────────
#  ENTRY POINT
# ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="NetPrint Feature Extractor")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Process files but don't write CSV"
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print summary of existing features.csv and exit"
    )
    args = parser.parse_args()

    if args.summary:
        print_summary()
    else:
        rows = build_csv(dry_run=args.dry_run)
        if not args.dry_run and rows:
            print()
            print_summary()