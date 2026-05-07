# # from scapy.all import sniff, IP, wrpcap
# # import socket
# # import requests
# # import threading
# # import time
# # class PacketsCapturing:

# #     def captureBaseline(self, duration=5):
# #         """Capture background noise with no traffic generated"""
# #         print("Capturing baseline noise...")
# #         baseline = sniff(timeout=duration)
# #         baseline_ips = set()
# #         for pkt in baseline:
# #             if pkt.haslayer(IP):
# #                 baseline_ips.add(pkt[IP].src)
# #                 baseline_ips.add(pkt[IP].dst)
# #         print(f"Baseline: {len(baseline)} packets, {len(baseline_ips)} IPs")
# #         return baseline_ips

# #     import ipaddress

# #     def isPrivateIP(self, ip):
# #         """Returns True if IP is local/private — should not be used for expansion"""
# #         try:
# #             return ipaddress.ip_address(ip).is_private
# #         except:
# #             return False

# #     def capture(self, url, duration, filename="temp_capture"):
# #         try:
# #             domain = url.replace("https://", "").replace("http://", "").split("/")[0].split("?")[0]
# #             seed_ips = self.getRealIPs(url)
# #         except Exception as e:
# #             print(f"Could not get ips for: {domain} - {e}")
# #             seed_ips = set()

# #         baseline_ips = self.captureBaseline(duration=3)

# #         traffic_thread = threading.Thread(target=self.generateTraffic, args=(url,))
# #         traffic_thread.start()

# #         all_packets = sniff(timeout=duration)
# #         traffic_thread.join()

# #         # ── Build related IPs ─────────────────────────────────
# #         related_ips = set(seed_ips)

# #         # Only ONE pass — and never expand through private IPs
# #         for pkt in all_packets:
# #             if pkt.haslayer(IP):
# #                 src = pkt[IP].src
# #                 dst = pkt[IP].dst

# #                 if src in related_ips and not self.isPrivateIP(dst):
# #                     related_ips.add(dst)
# #                 if dst in related_ips and not self.isPrivateIP(src):
# #                     related_ips.add(src)

# #         # Remove baseline noise
# #         related_ips -= baseline_ips

# #         # Remove private IPs from final set
# #         related_ips = {ip for ip in related_ips if not self.isPrivateIP(ip)}

# #         filtered = [
# #             pkt for pkt in all_packets
# #             if pkt.haslayer(IP) and (
# #                 pkt[IP].src in related_ips or
# #                 pkt[IP].dst in related_ips
# #             )
# #         ]

# #         print(f"Captured {len(filtered)} packets for {domain} "
# #             f"({len(related_ips)} related IPs found)")

# #         self.createCaputureFile(filtered, filename)
# #         return filtered

# #     def filterPacketsByIPs(self, packets, target_ips):
# #         filtered = []
# #         for pkt in packets:
# #             if pkt.haslayer(IP):
# #                 if pkt[IP].dst in target_ips or pkt[IP].src in target_ips:
# #                     filtered.append(pkt)
# #         return filtered


# #     def generateTraffic(self, url):
# #         from selenium import webdriver
# #         from selenium.webdriver.chrome.options import Options
# #         from selenium.webdriver.chrome.service import Service
# #         from webdriver_manager.chrome import ChromeDriverManager
# #         import time

# #         options = Options()
# #         options.add_argument("--headless")
# #         options.add_argument("--no-sandbox")
# #         options.add_argument("--disable-dev-shm-usage")
# #         options.add_argument("--disable-gpu")
# #         options.add_argument("--log-level=3")  # suppress Chrome logs

# #         try:
# #             driver = webdriver.Chrome(
# #                 service=Service(ChromeDriverManager().install()),
# #                 options=options
# #             )
# #             driver.set_page_load_timeout(15)
# #             driver.get(url)
# #             time.sleep(5)
# #             driver.quit()
# #         except Exception as e:
# #             print(f"Browser traffic generation failed: {e}")
    
# #     def createCaputureFile(self, packets, filename="temp_capture"):
# #         try:
# #             wrpcap(f"captureFiles/{filename}.pcap", packets)
# #         except Exception as e:
# #             print("cannot create .pcap file", e)
    
# #     def getRealIPs(self, url):
# #         import socket
# #         real_ips = set()
        
# #         # Get all IPs DNS returns for this domain
# #         domain = url.replace("https://", "").replace("http://", "").split("/")[0]
# #         results = socket.getaddrinfo(domain, 443)
        
# #         for result in results:
# #             ip = result[4][0] #index 4 access the tuple in results and index 0 access the ip in the set
# #             real_ips.add(ip)
# #             print(f"DNS returned IP: {ip}")
        
# #         return real_ips


# # if __name__ == "__main__":
# #     pc = PacketsCapturing()
# #     pkt = pc.capture("https://ghazanfartaqi.github.io/portfolioGT/", 10)

# #     # for p in pkt:
# #     #     p.show()
# #     # ips = pc.getRealIPs("https://ghazanfartaqi.github.io/portfolioGT/")
# #     # print(ips)
    

# from scapy.all import sniff, IP, wrpcap
# import socket
# import requests
# import threading
# import ipaddress
# import os

# class PacketsCapturing:

#     def capture(self, url, duration, filename="temp_capture"):
#         try:
#             domain = url.replace("https://", "").replace("http://", "").split("/")[0].split("?")[0]
#             seed_ips = self.getRealIPs(url)
#         except Exception as e:
#             print(f"Could not get ips for: {domain} - {e}")
#             seed_ips = set()

#         # ── Step 1: Capture baseline noise ────────────────
#         baseline_ips = self.captureBaseline(duration=3)

#         # ── Step 2: Start Selenium traffic ────────────────
#         traffic_thread = threading.Thread(
#             target=self.generateTraffic, args=(url,)
#         )
#         traffic_thread.start()

#         # ── Step 3: Sniff all packets ──────────────────────
#         all_packets = sniff(timeout=duration)
#         traffic_thread.join()

#         # ── Step 4: Build related IP set ──────────────────
#         # Start with seed IPs (main domain)
#         related_ips = set(seed_ips)

#         # One pass expansion — only through public IPs
#         for pkt in all_packets:
#             if pkt.haslayer(IP):
#                 src = pkt[IP].src
#                 dst = pkt[IP].dst
#                 if src in related_ips and not self.isNoiseIP(dst):
#                     related_ips.add(dst)
#                 if dst in related_ips and not self.isNoiseIP(src):
#                     related_ips.add(src)

#         # Remove baseline noise and private IPs
#         related_ips -= baseline_ips
#         related_ips  = {ip for ip in related_ips
#                         if not self.isNoiseIP(ip)}

#         # ── Step 5: Filter to related packets only ─────────
#         filtered = [
#             pkt for pkt in all_packets
#             if pkt.haslayer(IP) and (
#                 pkt[IP].src in related_ips or
#                 pkt[IP].dst in related_ips
#             )
#         ]

#         print(f"Captured {len(filtered)} packets for {domain} "
#               f"({len(related_ips)} related IPs)")

#         self.createCaptureFile(filtered, filename)
#         return filtered

#     def captureBaseline(self, duration=3):
#         """
#         Capture background noise BEFORE generating any traffic.
#         Returns the set of IPs seen during baseline — these are
#         system noise (Windows Update, DNS, etc.) and will be
#         excluded from the real capture.
#         """
#         print("Capturing baseline noise...")
#         baseline_pkts = sniff(timeout=duration)
#         baseline_ips  = set()
#         for pkt in baseline_pkts:
#             if pkt.haslayer(IP):
#                 src = pkt[IP].src
#                 dst = pkt[IP].dst
#                 if not self.isNoiseIP(src): baseline_ips.add(src)
#                 if not self.isNoiseIP(dst): baseline_ips.add(dst)
#         print(f"Baseline: {len(baseline_pkts)} packets, "
#               f"{len(baseline_ips)} noise IPs excluded")
#         return baseline_ips

#     def generateTraffic(self, url):
#         """
#         V4: Use Selenium headless Chrome to simulate a real browser.
#         This triggers JS execution, CDN loads, video buffering etc.
#         Falls back to requests.get() if Selenium fails.
#         """
#         try:
#             from selenium import webdriver
#             from selenium.webdriver.chrome.options import Options
#             from selenium.webdriver.chrome.service import Service
#             from webdriver_manager.chrome import ChromeDriverManager

#             options = Options()
#             options.add_argument("--headless")
#             options.add_argument("--no-sandbox")
#             options.add_argument("--disable-dev-shm-usage")
#             options.add_argument("--disable-gpu")
#             options.add_argument("--log-level=3")
#             options.page_load_strategy = "none"  # don't wait for full load

#             driver = webdriver.Chrome(
#                 service=Service(ChromeDriverManager().install()),
#                 options=options
#             )
#             driver.get(url)

#             import time
#             time.sleep(10)  # let traffic flow for 10s

#             print(f"Browser loaded: {url}")
#             driver.quit()

#         except Exception as e:
#             print(f"Selenium failed: {e} — falling back to requests")
#             self.generateTrafficFallback(url)

#     def generateTrafficFallback(self, url):
#         """Fallback to requests if Selenium is not available"""
#         headers = {
#             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
#                           "AppleWebKit/537.36"
#         }
#         try:
#             requests.get(url, headers=headers, timeout=10)
#         except requests.exceptions.RequestException as e:
#             print(f"Traffic generation failed: {e}")

#     def filterPacketsByIPs(self, packets, target_ips):
#         filtered = []
#         for pkt in packets:
#             if pkt.haslayer(IP):
#                 if (pkt[IP].dst in target_ips or
#                         pkt[IP].src in target_ips):
#                     filtered.append(pkt)
#         return filtered

#     def isNoiseIP(self, ip):
#         """
#         Returns True if IP is noise — private, multicast,
#         loopback, link-local, or reserved.
#         These IPs should never be used for expansion or filtering.
#         """
#         try:
#             addr = ipaddress.ip_address(ip)
#             return (
#                 addr.is_private    or  # 192.168.x.x, 10.x.x.x, 172.16-31.x.x
#                 addr.is_multicast  or  # 224.x.x.x, 239.x.x.x (mDNS, SSDP)
#                 addr.is_loopback   or  # 127.x.x.x
#                 addr.is_link_local or  # 169.254.x.x
#                 addr.is_reserved       # other IANA reserved
#             )
#         except Exception:
#             return True  # if unparseable, treat as noise

#     def createCaptureFile(self, packets, filename="temp_capture"):
#         try:
#             save_path = os.path.join(
#                 os.path.dirname(os.path.abspath(__file__)),
#                 "captureFiles",
#                 f"{filename}.pcap"
#             )
#             os.makedirs(os.path.dirname(save_path), exist_ok=True)
#             wrpcap(save_path, packets)
#             print(f"Saved: {save_path}")
#         except Exception as e:
#             print(f"Cannot create .pcap file: {e}")

#     def getRealIPs(self, url):
#         real_ips = set()
#         domain   = url.replace("https://", "").replace("http://", "").split("/")[0].split("?")[0]
#         try:
#             results = socket.getaddrinfo(domain, 443)
#             for result in results:
#                 ip = result[4][0]
#                 if not self.isNoiseIP(ip):
#                     real_ips.add(ip)
#                     print(f"DNS returned IP: {ip}")
#         except Exception as e:
#             print(f"DNS resolution failed for {domain}: {e}")
#         return real_ips


# if __name__ == "__main__":
#     pc  = PacketsCapturing()
#     pkt = pc.capture("https://www.youtube.com", 15)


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

        # One pass — only expand through public IPs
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
            time.sleep(12)

            try:
                driver.execute_script("window.scrollTo(0, 500)")
                time.sleep(2)
                driver.execute_script("window.scrollTo(0, 0)")
            except:
                pass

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