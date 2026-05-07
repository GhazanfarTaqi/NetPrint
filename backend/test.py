# import time
# import os
# import json
# from datetime import datetime
# import sys

# # ── Path setup ────────────────────────────────────────────
# # This file is at: backend/test/test.py
# # BACKEND_DIR points to: backend/
# BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
# CAPTURE_DIR = os.path.join(BACKEND_DIR, 'captureFiles')
# RESULTS_DIR = os.path.dirname(__file__)   # save reports next to test.py

# sys.path.insert(0, BACKEND_DIR)

# from packetsCapturing import PacketsCapturing
# from extract import Extract
# from fingerprint import Fingerprint
# from classify import Classifier

# # ── Initialize pipeline ───────────────────────────────────
# pc = PacketsCapturing()
# fe = Extract()
# fp = Fingerprint()
# cl = Classifier()

# # ── Test targets ──────────────────────────────────────────
# TEST_TARGETS = [
#     # Static Content
#     {"url": "https://example.com",           "expected": "Static Content"},
#     {"url": "https://wikipedia.org",          "expected": "Static Content"},
#     {"url": "https://www.gnu.org",            "expected": "Static Content"},
#     {"url": "https://arxiv.org",              "expected": "Static Content"},
#     {"url": "https://news.ycombinator.com",   "expected": "Static Content"},

#     # API Heavy
#     {"url": "https://api.github.com",                        "expected": "API-Heavy"},
#     {"url": "https://api.ipify.org?format=json",             "expected": "API-Heavy"},
#     {"url": "https://jsonplaceholder.typicode.com/posts",    "expected": "API-Heavy"},
#     {"url": "https://pokeapi.co/api/v2/pokemon/ditto",       "expected": "API-Heavy"},
#     {"url": "https://httpbin.org/get",                       "expected": "API-Heavy"},

#     # Social Media
#     {"url": "https://reddit.com",     "expected": "Social Media"},
#     {"url": "https://twitter.com",    "expected": "Social Media"},
#     {"url": "https://facebook.com",   "expected": "Social Media"},
#     {"url": "https://linkedin.com",   "expected": "Social Media"},
#     {"url": "https://discord.com",    "expected": "Social Media"},

#     # Streaming
#     {"url": "https://youtube.com",    "expected": "Streaming"},
#     {"url": "https://twitch.tv",      "expected": "Streaming"},
#     {"url": "https://netflix.com",    "expected": "Streaming"},
#     {"url": "https://spotify.com",    "expected": "Streaming"},
#     {"url": "https://vimeo.com",      "expected": "Streaming"},
# ]

# CAPTURE_DURATION = 10

# def run_tests():
#     total = len(TEST_TARGETS)
#     print(f"\n STARTING BATCH TEST — {total} targets")
#     print(f" Estimated time: ~{int(total * CAPTURE_DURATION / 60)} minutes")
#     print(f" Backend dir  : {BACKEND_DIR}")
#     print(f" Capture dir  : {CAPTURE_DIR}")
#     print(f" Results dir  : {RESULTS_DIR}")
#     print("=" * 60)

#     # Make sure captureFiles folder exists
#     os.makedirs(CAPTURE_DIR, exist_ok=True)

#     results = []
#     stats = {
#         "total"    : total,
#         "success"  : 0,
#         "failed"   : 0,
#         "match"    : 0,
#         "mismatch" : 0,
#         "behaviors": {}
#     }

#     start_time = time.time()

#     for idx, target in enumerate(TEST_TARGETS, 1):
#         url      = target["url"]
#         expected = target["expected"]

#         print(f"\n[{idx}/{total}] {url}")
#         print(f"  Expected: {expected}")

#         try:
#             # Step 1 — Capture
#             filename  = f"test_{idx}"
#             pcap_path = os.path.join(CAPTURE_DIR, f"{filename}.pcap")

#             pc.capture(url, CAPTURE_DURATION, filename)

#             # Step 2 — Extract
#             features = fe.FeatureExtraction(pcap_path)
#             if features is None:
#                 raise Exception("No packets captured — check admin privileges")

#             # Step 3 — Fingerprint
#             signature = fp.generate(url, features)

#             # Step 4 — Classify
#             result = cl.classify(signature)

#             actual     = result.get("behavior_label", "Unknown")
#             confidence = result.get("confidence", 0)

#             is_match = actual == expected
#             status   = "MATCH" if is_match else "MISMATCH"

#             if is_match:
#                 stats["match"] += 1
#             else:
#                 stats["mismatch"] += 1

#             stats["success"] += 1
#             stats["behaviors"][actual] = stats["behaviors"].get(actual, 0) + 1

#             print(f"  Actual  : {actual} ({confidence}% confidence)")
#             print(f"  Packets : {result.get('total_packets')} | Bytes: {result.get('total_bytes')} | IPs: {len(result.get('unique_ips', []))}")
#             print(f"  Status  : {status}")

#             results.append({
#                 "id"           : idx,
#                 "url"          : url,
#                 "expected"     : expected,
#                 "actual"       : actual,
#                 "confidence"   : confidence,
#                 "status"       : status,
#                 "total_packets": result.get("total_packets"),
#                 "total_bytes"  : result.get("total_bytes"),
#                 "unique_ips"   : len(result.get("unique_ips", [])),
#                 "dns_queries"  : len(result.get("dns_queries", [])),
#                 "error"        : None
#             })

#             # Clean up pcap after test
#             if os.path.exists(pcap_path):
#                 os.remove(pcap_path)

#         except Exception as e:
#             stats["failed"] += 1
#             print(f"  ERROR: {e}")
#             results.append({
#                 "id"      : idx,
#                 "url"     : url,
#                 "expected": expected,
#                 "actual"  : "ERROR",
#                 "status"  : "FAIL",
#                 "error"   : str(e)
#             })

#     # ── Write results ─────────────────────────────────────
#     total_time = round(time.time() - start_time, 2)
#     timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
#     accuracy   = round(stats["match"] / stats["success"] * 100, 1) if stats["success"] > 0 else 0

#     # JSON report — saved next to test.py
#     json_file = os.path.join(RESULTS_DIR, f"test_results_{timestamp}.json")
#     with open(json_file, "w", encoding="utf-8") as f:
#         json.dump(results, f, indent=4)

#     # Text report — saved next to test.py
#     txt_file = os.path.join(RESULTS_DIR, f"test_summary_{timestamp}.txt")
#     with open(txt_file, "w", encoding="utf-8") as f:
#         f.write("=" * 50 + "\n")
#         f.write(" NETPRINT — BATCH TEST REPORT\n")
#         f.write("=" * 50 + "\n")
#         f.write(f"Date       : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
#         f.write(f"Duration   : {total_time}s total ({CAPTURE_DURATION}s per site)\n\n")

#         f.write("--- SUMMARY ---\n")
#         f.write(f"Total Tests : {stats['total']}\n")
#         f.write(f"Successful  : {stats['success']}\n")
#         f.write(f"Failed      : {stats['failed']}\n")
#         f.write(f"Correct     : {stats['match']}\n")
#         f.write(f"Incorrect   : {stats['mismatch']}\n")
#         f.write(f"Accuracy    : {accuracy}%\n\n")

#         f.write("--- BEHAVIOR DISTRIBUTION ---\n")
#         for behavior, count in stats["behaviors"].items():
#             f.write(f"  {behavior}: {count}\n")

#         f.write("\n--- DETAILED RESULTS ---\n")
#         for r in results:
#             if r["status"] == "FAIL":
#                 f.write(f"[FAIL] {r['url']}\n")
#                 f.write(f"       Error: {r['error']}\n\n")
#             else:
#                 match_icon = "PASS" if r["status"] == "MATCH" else "FAIL"
#                 f.write(f"[{match_icon}] {r['url']}\n")
#                 f.write(f"       Expected : {r['expected']}\n")
#                 f.write(f"       Actual   : {r['actual']} ({r['confidence']}%)\n")
#                 f.write(f"       Packets  : {r['total_packets']} | Bytes: {r['total_bytes']} | IPs: {r['unique_ips']}\n\n")

#     # ── Print summary ─────────────────────────────────────
#     print("\n" + "=" * 60)
#     print(" BATCH COMPLETE")
#     print("=" * 60)
#     print(f" Total      : {stats['total']}")
#     print(f" Successful : {stats['success']}")
#     print(f" Failed     : {stats['failed']}")
#     print(f" Correct    : {stats['match']}")
#     print(f" Incorrect  : {stats['mismatch']}")
#     print(f" Accuracy   : {accuracy}%")
#     print(f" Time       : {total_time}s")
#     print(f"\n JSON   → {json_file}")
#     print(f" Report → {txt_file}")


# if __name__ == "__main__":
#     run_tests()
# import time
# import os
# import json
# from datetime import datetime

# from packetsCapturing import PacketsCapturing
# from extract import Extract
# from fingerprint import Fingerprint
# from classify import Classifier

# # ── Initialize your pipeline ──────────────────────────────
# pc = PacketsCapturing()
# fe = Extract()
# fp = Fingerprint()
# cl = Classifier()

# # ── Test targets ──────────────────────────────────────────
# TEST_TARGETS = [
#     # Static Content
#     {"url": "https://example.com",           "expected": "Static Content"},
#     {"url": "https://wikipedia.org",          "expected": "Static Content"},
#     {"url": "https://www.gnu.org",            "expected": "Static Content"},
#     {"url": "https://arxiv.org",              "expected": "Static Content"},
#     {"url": "https://news.ycombinator.com",   "expected": "Static Content"},

#     # API Heavy
#     {"url": "https://api.github.com",                        "expected": "API-Heavy"},
#     {"url": "https://api.ipify.org?format=json",             "expected": "API-Heavy"},
#     {"url": "https://jsonplaceholder.typicode.com/posts",    "expected": "API-Heavy"},
#     {"url": "https://pokeapi.co/api/v2/pokemon/ditto",       "expected": "API-Heavy"},
#     {"url": "https://httpbin.org/get",                       "expected": "API-Heavy"},

#     # Social Media
#     {"url": "https://reddit.com",     "expected": "Social Media"},
#     {"url": "https://twitter.com",    "expected": "Social Media"},
#     {"url": "https://facebook.com",   "expected": "Social Media"},
#     {"url": "https://linkedin.com",   "expected": "Social Media"},
#     {"url": "https://discord.com",    "expected": "Social Media"},

#     # Streaming
#     {"url": "https://youtube.com",    "expected": "Streaming"},
#     {"url": "https://twitch.tv",      "expected": "Streaming"},
#     {"url": "https://netflix.com",    "expected": "Streaming"},
#     {"url": "https://spotify.com",    "expected": "Streaming"},
#     {"url": "https://vimeo.com",      "expected": "Streaming"},
# ]

# CAPTURE_DURATION = 10   # seconds per site

# def run_tests():
#     total = len(TEST_TARGETS)
#     print(f"\n STARTING BATCH TEST — {total} targets")
#     print(f" Estimated time: ~{int(total * CAPTURE_DURATION / 60)} minutes")
#     print("=" * 60)

#     results = []
#     stats = {
#         "total"   : total,
#         "success" : 0,
#         "failed"  : 0,
#         "match"   : 0,
#         "mismatch": 0,
#         "behaviors": {}
#     }

#     start_time = time.time()

#     for idx, target in enumerate(TEST_TARGETS, 1):
#         url      = target["url"]
#         expected = target["expected"]

#         print(f"\n[{idx}/{total}] {url}")
#         print(f"  Expected: {expected}")

#         try:
#             # Step 1 — Capture
#             filename = f"test_{idx}"
#             packets = pc.capture(url, CAPTURE_DURATION, filename)

#             pcap_path = f"captureFiles/{filename}.pcap"

#             # Step 2 — Extract
#             features = fe.FeatureExtraction(pcap_path)
#             if features is None:
#                 raise Exception("No packets captured — check admin privileges")

#             # Step 3 — Fingerprint
#             signature = fp.generate(url, features)

#             # Step 4 — Classify
#             result = cl.classify(signature)

#             actual    = result.get("behavior_label", "Unknown")
#             confidence = result.get("confidence", 0)

#             # Check match
#             is_match = actual == expected
#             status   = "MATCH" if is_match else "MISMATCH"

#             if is_match:
#                 stats["match"] += 1
#             else:
#                 stats["mismatch"] += 1

#             stats["success"] += 1
#             stats["behaviors"][actual] = stats["behaviors"].get(actual, 0) + 1

#             print(f"  Actual  : {actual} ({confidence}% confidence)")
#             print(f"  Packets : {result.get('total_packets')} | Bytes: {result.get('total_bytes')} | IPs: {len(result.get('unique_ips', []))}")
#             print(f"  Status  : {status}")

#             results.append({
#                 "id"          : idx,
#                 "url"         : url,
#                 "expected"    : expected,
#                 "actual"      : actual,
#                 "confidence"  : confidence,
#                 "status"      : status,
#                 "total_packets": result.get("total_packets"),
#                 "total_bytes" : result.get("total_bytes"),
#                 "unique_ips"  : len(result.get("unique_ips", [])),
#                 "dns_queries" : len(result.get("dns_queries", [])),
#                 "error"       : None
#             })

#             # Clean up pcap after test
#             if os.path.exists(pcap_path):
#                 os.remove(pcap_path)

#         except Exception as e:
#             stats["failed"] += 1
#             print(f"  ERROR: {e}")
#             results.append({
#                 "id"      : idx,
#                 "url"     : url,
#                 "expected": expected,
#                 "actual"  : "ERROR",
#                 "status"  : "FAIL",
#                 "error"   : str(e)
#             })

#     # ── Write results ─────────────────────────────────────
#     total_time = round(time.time() - start_time, 2)
#     timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")

#     # JSON report
#     json_file = f"test_results_{timestamp}.json"
#     with open(json_file, "w", encoding='utf-8') as f:
#         json.dump(results, f, indent=4)

#     # Text report
#     txt_file = f"test_summary_{timestamp}.txt"
#     accuracy = round(stats["match"] / stats["success"] * 100, 1) if stats["success"] > 0 else 0

#     with open(txt_file, "w", encoding='utf-8') as f:
#         f.write("=" * 50 + "\n")
#         f.write(" NETPRINT — BATCH TEST REPORT\n")
#         f.write("=" * 50 + "\n")
#         f.write(f"Date       : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
#         f.write(f"Duration   : {total_time}s total ({CAPTURE_DURATION}s per site)\n\n")

#         f.write("--- SUMMARY ---\n")
#         f.write(f"Total Tests : {stats['total']}\n")
#         f.write(f"Successful  : {stats['success']}\n")
#         f.write(f"Failed      : {stats['failed']}\n")
#         f.write(f"Correct     : {stats['match']}\n")
#         f.write(f"Incorrect   : {stats['mismatch']}\n")
#         f.write(f"Accuracy    : {accuracy}%\n\n")

#         f.write("--- BEHAVIOR DISTRIBUTION ---\n")
#         for behavior, count in stats["behaviors"].items():
#             f.write(f"  {behavior}: {count}\n")

#         f.write("\n--- DETAILED RESULTS ---\n")
#         for r in results:
#             if r["status"] == "FAIL":
#                 f.write(f"[FAIL]    {r['url']}\n")
#                 f.write(f"          Error: {r['error']}\n\n")
#             else:
#                 match_icon = "✓" if r["status"] == "MATCH" else "✗"
#                 f.write(f"[{match_icon}] {r['url']}\n")
#                 f.write(f"    Expected : {r['expected']}\n")
#                 f.write(f"    Actual   : {r['actual']} ({r['confidence']}%)\n")
#                 f.write(f"    Packets  : {r['total_packets']} | Bytes: {r['total_bytes']} | IPs: {r['unique_ips']}\n\n")

#     # ── Print summary ─────────────────────────────────────
#     print("\n" + "=" * 60)
#     print(" BATCH COMPLETE")
#     print("=" * 60)
#     print(f" Total      : {stats['total']}")
#     print(f" Successful : {stats['success']}")
#     print(f" Failed     : {stats['failed']}")
#     print(f" Correct    : {stats['match']}")
#     print(f" Incorrect  : {stats['mismatch']}")
#     print(f" Accuracy   : {accuracy}%")
#     print(f" Time       : {total_time}s")
#     print(f"\n JSON  → {json_file}")
#     print(f" Report → {txt_file}")


# if __name__ == "__main__":
#     run_tests()

import time
import os
import json
from datetime import datetime
import sys

# ── Path setup ────────────────────────────────────────────
BACKEND_DIR = os.path.abspath(os.path.dirname(__file__))
CAPTURE_DIR = os.path.join(BACKEND_DIR, 'captureFiles')
RESULTS_DIR = BACKEND_DIR

sys.path.insert(0, BACKEND_DIR)

from packetsCapturing import PacketsCapturing
from extract import Extract
from fingerprint import Fingerprint
from classify import Classifier

# ── Initialize pipeline ───────────────────────────────────
pc = PacketsCapturing()
fe = Extract()
fp = Fingerprint()
cl = Classifier()

# ── Test targets ──────────────────────────────────────────
TEST_TARGETS = [
    # Static Content
    {"url": "https://example.com",           "expected": "Static Content"},
    {"url": "https://wikipedia.org",          "expected": "Static Content"},
    {"url": "https://www.gnu.org",            "expected": "Static Content"},
    {"url": "https://arxiv.org",              "expected": "Static Content"},
    {"url": "https://news.ycombinator.com",   "expected": "Static Content"},

    # API Heavy
    {"url": "https://api.github.com",                      "expected": "API-Heavy"},
    {"url": "https://jsonplaceholder.typicode.com/posts",  "expected": "API-Heavy"},
    {"url": "https://pokeapi.co/api/v2/pokemon/ditto",     "expected": "API-Heavy"},
    {"url": "https://httpbin.org/get",                     "expected": "API-Heavy"},
    {"url": "https://api.coindesk.com/v1/bpi/currentprice.json", "expected": "API-Heavy"},

    # Social Media
    {"url": "https://reddit.com",     "expected": "Social Media"},
    {"url": "https://twitter.com",    "expected": "Social Media"},
    {"url": "https://facebook.com",   "expected": "Social Media"},
    {"url": "https://linkedin.com",   "expected": "Social Media"},
    {"url": "https://discord.com",    "expected": "Social Media"},

    # Streaming
    {"url": "https://youtube.com",    "expected": "Streaming"},
    {"url": "https://twitch.tv",      "expected": "Streaming"},
    {"url": "https://netflix.com",    "expected": "Streaming"},
    {"url": "https://spotify.com",    "expected": "Streaming"},
    {"url": "https://vimeo.com",      "expected": "Streaming"},
]

CAPTURE_DURATION = 15  # increased for Selenium to fully load pages

# ── Selenium pre-flight check ─────────────────────────────
def check_selenium():
    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.options import Options
        from selenium.webdriver.chrome.service import Service
        from webdriver_manager.chrome import ChromeDriverManager

        options = Options()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--log-level=3")

        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=options
        )
        driver.get("https://example.com")
        driver.quit()
        print("  Selenium OK — headless Chrome working")
        return True
    except Exception as e:
        print(f"  Selenium FAILED: {e}")
        print("  Fix: pip install selenium webdriver-manager")
        return False


def run_tests():
    total = len(TEST_TARGETS)
    print(f"\n STARTING BATCH TEST — {total} targets")
    print(f" Estimated time: ~{int(total * CAPTURE_DURATION / 60)} minutes")
    print(f" Capture dir  : {CAPTURE_DIR}")
    print(f" Results dir  : {RESULTS_DIR}")
    print("=" * 60)

    # Pre-flight
    print("\n Checking Selenium...")
    if not check_selenium():
        print("\n Aborting — fix Selenium first.")
        return

    os.makedirs(CAPTURE_DIR, exist_ok=True)

    results = []
    stats = {
        "total"    : total,
        "success"  : 0,
        "failed"   : 0,
        "match"    : 0,
        "mismatch" : 0,
        "behaviors": {}
    }

    start_time = time.time()

    for idx, target in enumerate(TEST_TARGETS, 1):
        url      = target["url"]
        expected = target["expected"]

        print(f"\n[{idx}/{total}] {url}")
        print(f"  Expected: {expected}")

        filename  = f"test_{idx}"
        pcap_path = os.path.join(CAPTURE_DIR, f"{filename}.pcap")

        try:
            # Step 1 — Capture (Selenium loads page inside generateTraffic)
            pc.capture(url, CAPTURE_DURATION, filename)

            if not os.path.exists(pcap_path):
                raise Exception(f"pcap not created: {pcap_path}")

            # Step 2 — Extract
            features = fe.FeatureExtraction(pcap_path)
            if features is None:
                raise Exception("No packets captured — check admin privileges")

            # Step 3 — Fingerprint
            signature = fp.generate(url, features)

            # Step 4 — Classify
            result = cl.classify(signature)

            actual     = result.get("behavior_label", "Unknown")
            confidence = result.get("confidence", 0)
            is_match   = actual == expected
            status     = "MATCH" if is_match else "MISMATCH"

            if is_match: stats["match"]    += 1
            else:        stats["mismatch"] += 1

            stats["success"] += 1
            stats["behaviors"][actual] = stats["behaviors"].get(actual, 0) + 1

            n_ips = len(result.get("unique_ips",  []))
            n_dns = len(result.get("dns_queries", []))

            print(f"  Actual  : {actual} ({confidence}% confidence)")
            print(f"  Packets : {result.get('total_packets')} | "
                  f"Bytes: {result.get('total_bytes')} | "
                  f"IPs: {n_ips} | DNS: {n_dns}")
            print(f"  Protocols: {result.get('protocol_distribution', {})}")
            print(f"  Status  : {status}")

            results.append({
                "id"           : idx,
                "url"          : url,
                "expected"     : expected,
                "actual"       : actual,
                "confidence"   : confidence,
                "status"       : status,
                "total_packets": result.get("total_packets"),
                "total_bytes"  : result.get("total_bytes"),
                "unique_ips"   : n_ips,
                "dns_queries"  : n_dns,
                "protocols"    : result.get("protocol_distribution", {}),
                "error"        : None
            })

        except Exception as e:
            stats["failed"] += 1
            print(f"  ERROR: {e}")
            results.append({
                "id"      : idx,
                "url"     : url,
                "expected": expected,
                "actual"  : "ERROR",
                "status"  : "FAIL",
                "error"   : str(e)
            })

        finally:
            # Always clean up pcap
            if os.path.exists(pcap_path):
                os.remove(pcap_path)

    # ── Write results ─────────────────────────────────────
    total_time = round(time.time() - start_time, 2)
    timestamp  = datetime.now().strftime("%Y%m%d_%H%M%S")
    accuracy   = round(stats["match"] / stats["success"] * 100, 1) if stats["success"] > 0 else 0

    # JSON report
    json_file = os.path.join(RESULTS_DIR, f"test_results_{timestamp}.json")
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=4)

    # Text report
    txt_file = os.path.join(RESULTS_DIR, f"test_summary_{timestamp}.txt")
    with open(txt_file, "w", encoding="utf-8") as f:
        f.write("=" * 50 + "\n")
        f.write(" NETPRINT — BATCH TEST REPORT\n")
        f.write("=" * 50 + "\n")
        f.write(f"Date       : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"Duration   : {total_time}s total ({CAPTURE_DURATION}s per site)\n\n")

        f.write("--- SUMMARY ---\n")
        f.write(f"Total Tests : {stats['total']}\n")
        f.write(f"Successful  : {stats['success']}\n")
        f.write(f"Failed      : {stats['failed']}\n")
        f.write(f"Correct     : {stats['match']}\n")
        f.write(f"Incorrect   : {stats['mismatch']}\n")
        f.write(f"Accuracy    : {accuracy}%\n\n")

        f.write("--- BEHAVIOR DISTRIBUTION ---\n")
        for behavior, count in stats["behaviors"].items():
            f.write(f"  {behavior}: {count}\n")

        f.write("\n--- DETAILED RESULTS ---\n")
        for r in results:
            if r["status"] == "FAIL":
                f.write(f"[FAIL] {r['url']}\n")
                f.write(f"       Error: {r['error']}\n\n")
            else:
                icon = "PASS" if r["status"] == "MATCH" else "FAIL"
                f.write(f"[{icon}] {r['url']}\n")
                f.write(f"       Expected  : {r['expected']}\n")
                f.write(f"       Actual    : {r['actual']} ({r['confidence']}%)\n")
                f.write(f"       Packets   : {r['total_packets']} | "
                        f"Bytes: {r['total_bytes']} | "
                        f"IPs: {r['unique_ips']} | "
                        f"DNS: {r['dns_queries']}\n")
                f.write(f"       Protocols : {r['protocols']}\n\n")

    # ── Print summary ─────────────────────────────────────
    print("\n" + "=" * 60)
    print(" BATCH COMPLETE")
    print("=" * 60)
    print(f" Total      : {stats['total']}")
    print(f" Successful : {stats['success']}")
    print(f" Failed     : {stats['failed']}")
    print(f" Correct    : {stats['match']}")
    print(f" Incorrect  : {stats['mismatch']}")
    print(f" Accuracy   : {accuracy}%")
    print(f" Time       : {total_time}s")
    print(f"\n JSON   → {json_file}")
    print(f" Report → {txt_file}")


if __name__ == "__main__":
    run_tests()