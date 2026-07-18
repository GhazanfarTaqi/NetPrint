"""
NetPrint - ML Training Data Collector
======================================
Uses your existing PacketsCapturing class to collect
labeled pcap files for ML training.

Drop this file in your NetPrint/ root (same level as capture.py).

Folder structure created:
    dataset/
        streaming/
            youtube_com_01.pcap
            ...
        social_media/
        shopping/
        news/
        gaming/

Usage:
    python collect_data.py                        # collect everything
    python collect_data.py --category streaming   # one category only
    python collect_data.py --summary              # check progress
    python collect_data.py --captures 20          # change captures per site
"""

import os
import time
import argparse

# ── Import your existing capture class ─────────────────────────
from packetsCapturing import PacketsCapturing

# ───────────────────────────────────────────────────────────────
#  CONFIGURATION
# ───────────────────────────────────────────────────────────────

CAPTURE_DURATION  = 15      # seconds per capture (passed to your capture())
CAPTURES_PER_SITE = 25      # how many pcap files per site
DATASET_DIR       = "dataset"

# SITES = {
#     "streaming": [
#         "https://www.youtube.com",
#         "https://www.twitch.tv",
#         "https://www.netflix.com",
#     ],
#     "social_media": [
#         "https://www.instagram.com",
#         "https://twitter.com",
#         "https://www.facebook.com",
#     ],
#     "shopping": [
#         "https://www.amazon.com",
#         "https://www.daraz.pk",
#         "https://www.aliexpress.com",
#     ],
#     "news": [
#         "https://www.bbc.com",
#         "https://www.dawn.com",
#         "https://www.cnn.com",
#     ],
#     "gaming": [
#         "https://store.steampowered.com",
#         "https://www.ign.com",
#         "https://www.epicgames.com",
#     ],
# }
SITES = {
    "static": [
        "https://docs.stripe.com",
        "https://gohugo.io",
        "https://docusaurus.io",
    ],
    "social_media": [
        "https://www.threads.net",
        "https://www.reddit.com",
        "https://www.linkedin.com",
    ],
    "streaming": [
        "https://www.spotify.com",
        "https://www.soundcloud.com",
        "https://kick.com",
    ],
    "api_heavy": [
        "https://www.skyscanner.net",
        "https://zapier.com",
        "https://www.perplexity.ai",
    ],
}

# ───────────────────────────────────────────────────────────────
#  HELPERS
# ───────────────────────────────────────────────────────────────

def site_slug(url):
    """Turn a URL into a safe filename prefix. e.g. youtube_com"""
    slug = url.replace("https://", "").replace("http://", "")
    slug = slug.replace("www.", "").split("/")[0]
    return slug.replace(".", "_")


def setup_folders():
    for category in SITES:
        os.makedirs(os.path.join(DATASET_DIR, category), exist_ok=True)
    print(f"[✓] Dataset folders ready at ./{DATASET_DIR}/\n")


def already_exists(category, filename):
    path = os.path.join(DATASET_DIR, category, filename)
    return os.path.exists(path) and os.path.getsize(path) > 0


def print_summary():
    print("\n[Dataset Summary]")
    total = 0
    for category in SITES:
        folder = os.path.join(DATASET_DIR, category)
        if os.path.exists(folder):
            count = len([f for f in os.listdir(folder) if f.endswith(".pcap")])
        else:
            count = 0
        total += count
        target = len(SITES[category]) * CAPTURES_PER_SITE
        bar = "█" * (count // 2)
        print(f"  {category:<15} {bar}  {count}/{target}")
    print(f"\n  Total: {total} pcap files")


# ───────────────────────────────────────────────────────────────
#  CORE COLLECTION LOGIC
# ───────────────────────────────────────────────────────────────

def collect_site(capturer, url, category, resume=True):
    """
    Capture CAPTURES_PER_SITE pcap files for one URL.
    Uses your PacketsCapturing.capture() directly — all filtering
    (IP, CDN expansion, noise removal, time windowing) is handled
    by your existing code.
    """
    slug = site_slug(url)
    print(f"\n  [→] {url}")

    for i in range(1, CAPTURES_PER_SITE + 1):
        filename  = f"{slug}_{i:02d}.pcap"
        save_path = os.path.join(DATASET_DIR, category, filename)

        # Resume: skip if file already exists and has content
        if resume and already_exists(category, filename):
            print(f"      [skip] {filename} already exists")
            continue

        print(f"      [{i:02d}/{CAPTURES_PER_SITE}] Capturing {filename} ...", end=" ", flush=True)

        try:
            start = time.time()

            # ── Call your existing capture logic ──────────────
            # capture() handles: DNS resolution, Selenium visit,
            # IP filtering, CDN expansion, noise removal, pcap save
            #
            # We pass a temp filename then move to our dataset folder
            temp_name = f"_temp_{slug}_{i:02d}"
            packets   = capturer.capture(url, CAPTURE_DURATION, filename=temp_name)

            elapsed   = time.time() - start

            # Move from captureFiles/ to dataset/category/
            temp_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "captureFiles",
                f"{temp_name}.pcap"
            )

            if os.path.exists(temp_path):
                os.replace(temp_path, save_path)
                size_kb = os.path.getsize(save_path) / 1024
                pkt_count = len(packets) if packets else 0
                print(f"✓  {pkt_count} packets  |  {size_kb:.1f} KB  |  {elapsed:.1f}s")
            else:
                print(f"✗  pcap not saved (check captureFiles/ folder)")

        except Exception as e:
            print(f"✗  Error: {e}")

        # Small cooldown between captures to avoid rate limiting
        time.sleep(3)


def collect_category(capturer, category, resume=True):
    """Collect all sites within one category."""
    urls = SITES[category]
    total = len(urls) * CAPTURES_PER_SITE
    print(f"\n[►] Category: {category.upper()}  ({len(urls)} sites × {CAPTURES_PER_SITE} = {total} captures)")

    for url in urls:
        collect_site(capturer, url, category, resume=resume)

    print(f"\n[✓] {category} done.")


def collect_all(resume=True):
    """Collect data for every category."""
    setup_folders()

    total_sites    = sum(len(v) for v in SITES.values())
    total_captures = total_sites * CAPTURES_PER_SITE
    est_minutes    = (total_captures * (CAPTURE_DURATION + 15)) // 60

    print(f"[i] Plan   : {total_sites} sites × {CAPTURES_PER_SITE} captures = {total_captures} pcap files")
    print(f"[i] Duration: {CAPTURE_DURATION}s per capture")
    print(f"[i] Est. time: ~{est_minutes} minutes")
    print(f"[i] Resume mode: {'ON (skips existing files)' if resume else 'OFF (re-captures everything)'}")
    print("=" * 60)

    capturer = PacketsCapturing()

    for category in SITES:
        collect_category(capturer, category, resume=resume)

    print("\n" + "=" * 60)
    print_summary()


# ───────────────────────────────────────────────────────────────
#  ENTRY POINT
# ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="NetPrint ML Data Collector")

    parser.add_argument(
        "--category",
        type=str,
        default=None,
        help=f"Collect one category only. Options: {', '.join(SITES.keys())}"
    )
    parser.add_argument(
        "--no-resume",
        action="store_true",
        help="Re-capture even if pcap files already exist"
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Print dataset progress and exit"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=CAPTURE_DURATION,
        help=f"Capture duration in seconds (default: {CAPTURE_DURATION})"
    )
    parser.add_argument(
        "--captures",
        type=int,
        default=CAPTURES_PER_SITE,
        help=f"Captures per site (default: {CAPTURES_PER_SITE})"
    )

    args = parser.parse_args()

    # Apply CLI overrides
    CAPTURE_DURATION  = args.duration
    CAPTURES_PER_SITE = args.captures

    if args.summary:
        print_summary()

    elif args.category:
        setup_folders()
        capturer = PacketsCapturing()
        collect_category(capturer, args.category, resume=not args.no_resume)

    else:
        collect_all(resume=not args.no_resume)