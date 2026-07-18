import time
from scapy.all import sniff, IP, wrpcap
import socket
import requests
import threading
import ipaddress
import os


class PacketsCapturing:

    def capture(self, url, duration, filename="temp_capture"):
        try:
            domain = url.replace("https://", "").replace("http://", "").split("/")[0].split("?")[0]
            seed_ips = self.getRealIPs(url)
        except Exception as e:
            print(f"Could not get ips for: {domain} - {e}")
            seed_ips = set()

        # ── Shared state ───────────────────────────────────
        captured_packets = []
        capture_lock     = threading.Lock()
        stop_sniff       = threading.Event()

        # ── Start sniffer in background thread ────────────
        def sniff_thread():
            def packet_handler(pkt):
                if stop_sniff.is_set():
                    return
                with capture_lock:
                    captured_packets.append((pkt, time.time()))

            sniff(
                prn=packet_handler,
                timeout=duration + 5,
                store=False
            )

        sniffer = threading.Thread(target=sniff_thread)
        sniffer.start()

        # ── Small delay to let sniffer start ──────────────
        time.sleep(0.5)

        # ── Record start time then launch browser ─────────
        traffic_start = time.time()
        self.generateTraffic(url)
        traffic_end = time.time()

        # ── Stop sniffer ───────────────────────────────────
        stop_sniff.set()
        sniffer.join(timeout=3)

        # ── Only keep packets captured DURING browser load ─
        # Discard anything before browser started (baseline noise)
        relevant = [
            pkt for pkt, ts in captured_packets
            if ts >= traffic_start
        ]

        print(f"Total captured: {len(captured_packets)}, "
              f"relevant (after browser start): {len(relevant)}")

        # ── Build related IP set from seed ────────────────
        related_ips = set(seed_ips)

        # FIX 1: Multi-pass IP expansion (was single pass before)
        # 3 passes catches CDN chains where IPs reference each other
        for _ in range(3):
            for pkt in relevant:
                if pkt.haslayer(IP):
                    src = pkt[IP].src
                    dst = pkt[IP].dst
                    if src in related_ips and not self.isNoiseIP(dst):
                        related_ips.add(dst)
                    if dst in related_ips and not self.isNoiseIP(src):
                        related_ips.add(src)

        # Remove noise IPs
        related_ips = {ip for ip in related_ips if not self.isNoiseIP(ip)}

        # ── Filter to related packets only ─────────────────
        filtered = [
            pkt for pkt in relevant
            if pkt.haslayer(IP) and (
                pkt[IP].src in related_ips or
                pkt[IP].dst in related_ips
            )
        ]

        print(f"Captured {len(filtered)} packets for {domain} "
              f"({len(related_ips)} related IPs)")

        self.createCaptureFile(filtered, filename)
        return filtered

    def generateTraffic(self, url):
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            from selenium.webdriver.chrome.service import Service
            from webdriver_manager.chrome import ChromeDriverManager
            import time

            options = Options()
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--log-level=3")
            options.add_argument("--autoplay-policy=no-user-gesture-required")
            options.page_load_strategy = "none"

            driver = webdriver.Chrome(
                service=Service(ChromeDriverManager().install()),
                options=options
            )

            driver.get(url)
            time.sleep(5)  # let initial page load settle

            # FIX 2: Aggressive scrolling to generate sustained traffic
            # Simulates a real user reading the page — triggers lazy images,
            # infinite scroll, ad requests, analytics pings etc.
            try:
                for _ in range(6):
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight / 2)")
                    time.sleep(1.5)
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
                    time.sleep(1.5)
                    driver.execute_script("window.scrollTo(0, 0)")
                    time.sleep(1)
            except Exception as scroll_err:
                print(f"Scroll error (non-fatal): {scroll_err}")

            print(f"Browser loaded: {url}")
            driver.quit()

        except Exception as e:
            print(f"Selenium failed: {e} — falling back to requests")
            self.generateTrafficFallback(url)

    def generateTrafficFallback(self, url):
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36"
        }
        try:
            requests.get(url, headers=headers, timeout=10)
        except requests.exceptions.RequestException as e:
            print(f"Traffic generation failed: {e}")

    def isNoiseIP(self, ip):
        try:
            addr = ipaddress.ip_address(ip)
            return (
                addr.is_private    or
                addr.is_multicast  or
                addr.is_loopback   or
                addr.is_link_local or
                addr.is_reserved
            )
        except Exception:
            return True

    def createCaptureFile(self, packets, filename="temp_capture"):
        try:
            save_path = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "captureFiles",
                f"{filename}.pcap"
            )
            os.makedirs(os.path.dirname(save_path), exist_ok=True)
            wrpcap(save_path, packets)
            print(f"Saved: {save_path}")
        except Exception as e:
            print(f"Cannot create .pcap file: {e}")

    def getRealIPs(self, url):
        real_ips = set()
        domain   = url.replace("https://", "").replace("http://", "").split("/")[0].split("?")[0]
        try:
            results = socket.getaddrinfo(domain, 443)
            for result in results:
                ip = result[4][0]
                if not self.isNoiseIP(ip):
                    real_ips.add(ip)
                    print(f"DNS returned IP: {ip}")
        except Exception as e:
            print(f"DNS resolution failed for {domain}: {e}")
        return real_ips