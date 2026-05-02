from scapy.all import sniff, IP, wrpcap
import socket
import requests
import threading
import time
class PacketsCapturing:

    def capture(self , url, duration, filename="temp_capture"):
        try:
            domain = url.replace("https://", "").replace("http://", "").split("/")[0]
            ips = self.getRealIPs(url)
        except Exception as e:
            print(f"Could not get ips for: {domain} - {e}")
            return None

        traffic_thread = threading.Thread(target=self.generateTraffic, args=(url,))
        traffic_thread.start()

        packets = sniff( timeout=duration, iface=r"\Device\NPF_{B6FA279F-A89F-46A9-9817-81EF12D34FE9}")

        traffic_thread.join()

        filteredPackets = self.filterPacketsByIPs(packets, ips)
        print(f"Captured {len(filteredPackets)} packets for {domain}")

        self.createCaputureFile(filteredPackets, filename)

        return filteredPackets

    def filterPacketsByIPs(self, packets, target_ips):
        filtered = []
        for pkt in packets:
            if pkt.haslayer(IP):
                if pkt[IP].dst in target_ips or pkt[IP].src in target_ips:
                    filtered.append(pkt)
        return filtered

    def generateTraffic(self, url):
        # time.sleep(1)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        try:
            requests.get(url, headers=headers, timeout=10)
        except requests.exceptions.RequestException as e:
            print(f"Traffic generation failed: {e}")
    
    def createCaputureFile(self, packets, filename="temp_capture"):
        try:
            wrpcap(f"captureFiles/{filename}.pcap", packets)
        except Exception as e:
            print("cannot create .pcap file", e)
    
    def getRealIPs(self, url):
        import socket
        real_ips = set()
        
        # Get all IPs DNS returns for this domain
        domain = url.replace("https://", "").replace("http://", "").split("/")[0]
        results = socket.getaddrinfo(domain, 443)
        
        for result in results:
            ip = result[4][0] #index 4 access the tuple in results and index 0 access the ip in the set
            real_ips.add(ip)
            print(f"DNS returned IP: {ip}")
        
        return real_ips


if __name__ == "__main__":
    pc = PacketsCapturing()
    pkt = pc.capture("https://ghazanfartaqi.github.io/portfolioGT/", 10)

    # for p in pkt:
    #     p.show()
    # ips = pc.getRealIPs("https://ghazanfartaqi.github.io/portfolioGT/")
    # print(ips)
    